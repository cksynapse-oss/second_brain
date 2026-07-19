"""Second Brain v1 command-line interface.

Entry point: `sb` (defined in pyproject.toml `[project.scripts]`).

Commands:
  - `health`            — verify config + DB + pgvector stack
  - `init-db`           — run Alembic migrations
  - `concepts-reload`   — (re-)embed concept prototypes from YAML
  - `score`             — dry-run scoring on two items (by UUID)

Future PRs will add:
  - `digest` (PR 4)            — manually invoke the 08:30 digest for a date
  - `calibrate-threshold` (PR 6)   — set tau_high from labeled shadow data
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import NoReturn
from uuid import UUID

import typer
from rich.console import Console
from sqlalchemy import text
from sqlalchemy.sql.elements import TextClause

from second_brain.config import get_settings
from second_brain.db.session import (
    PgvectorVersionError,
    get_engine,
    verify_pgvector_version,
)

app = typer.Typer(
    add_completion=False,
    help="Second Brain v1 — a personal knowledge system.",
    no_args_is_help=True,
)

@app.callback()
def _root() -> None:
    """Root callback — ensures Typer registers commands as subcommands.

    Without this, a Typer app with a single @app.command() collapses the
    command into the top-level interface (so `sb` runs the one command and
    `sb health` errors with 'unexpected extra argument'). The callback,
    even as a no-op, promotes the app to a command group. Future commands
    added in later PRs will Just Work.
    """

_console = Console()


def _fail(message: str) -> NoReturn:
    """Print a failure message to stderr and exit non-zero.

    Centralized so every failure path has the same format: red 'FAIL' tag,
    message, exit 1. Makes shell composition (`sb health && ...`) reliable.
    """
    _console.print(f"[bold red]FAIL[/]  {message}", style=None)
    sys.exit(1)


@app.command()
def health() -> None:
    """Verify that config loads, DB is reachable, and pgvector >= 0.7.0.

    Exits 0 on green, 1 on any failure. Used as a precondition for
    `alembic upgrade head` and as a sanity probe before starting the webhook
    server.
    """
    # 1. Config loads (Pydantic validates every field; SecretStr fields
    #    resolve from .env). Any missing required secret fails loudly here.
    try:
        settings = get_settings()
    except Exception as e:
        _fail(f"Settings failed to load: {e}")

    _console.print(f"[green]OK[/]    Settings loaded (shadow_mode={settings.shadow_mode})")

    # 2. DB engine constructs + connects. pool_pre_ping on the engine will
    #    catch a dead connection on first use.
    try:
        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(_ping_sql())
    except Exception as e:
        _fail(f"Database unreachable at configured URL: {e}")

    _console.print("[green]OK[/]    Database connection established")

    # 3. pgvector extension present and >= MIN_PGVECTOR_VERSION.
    try:
        version = verify_pgvector_version(engine)
    except PgvectorVersionError as e:
        _fail(str(e))

    v_str = ".".join(str(x) for x in version)
    _console.print(f"[green]OK[/]    pgvector {v_str} meets minimum")

    # All green.
    _console.print("[bold green]health: all checks passed[/]")


@app.command()
def init_db() -> None:
    """Initialize the database (run Alembic migrations).

    This command runs `alembic upgrade head` programmatically, ensuring
    all tables are created. It also verifies pgvector requirements before
    migrating.
    """
    try:
        verify_pgvector_version()
    except PgvectorVersionError as e:
        _fail(f"pgvector version check failed: {e}")

    _console.print("[green]OK[/]    pgvector version verified")

    try:
        from alembic.config import Config
        from alembic import command

        alembic_cfg = Config("alembic.ini")
        command.upgrade(alembic_cfg, "head")
    except Exception as e:
        _fail(f"Alembic migration failed: {e}")

    _console.print("[bold green]Database initialization complete[/]")


@app.command()
def concepts_reload(
    path: str = typer.Option(
        "config/concepts.yaml",
        help="Path to concepts YAML file.",
    ),
) -> None:
    """Load or reload concept prototypes from YAML into the database.

    Reads config/concepts.yaml (or --path), embeds any new or changed
    concept prototype texts via OpenAI, and upserts them. Unchanged
    concepts are skipped (no API call, no cost).
    """
    from second_brain.concepts.loader import reload_concepts
    from second_brain.db.session import session_scope

    yaml_path = Path(path)
    try:
        with session_scope() as session:
            created, updated, unchanged = reload_concepts(session, yaml_path)
    except FileNotFoundError as e:
        _fail(str(e))
    except Exception as e:
        _fail(f"Concept reload failed: {e}")

    _console.print(
        f"[bold green]Concepts reloaded:[/] "
        f"{created} created, {updated} updated, {unchanged} unchanged"
    )


@app.command()
def score(
    item_a: str = typer.Argument(help="UUID of the first item."),
    item_b: str = typer.Argument(help="UUID of the second item."),
) -> None:
    """Dry-run the connection scoring formula on two items.

    Looks up both items by UUID, runs the spec formula, and prints the
    decomposed score. Does not create a Surfacing row.
    """
    from second_brain.connections.score import connection_score
    from second_brain.db.models import Item
    from second_brain.db.session import session_scope

    try:
        id_a = UUID(item_a)
        id_b = UUID(item_b)
    except ValueError:
        _fail("Both arguments must be valid UUIDs.")

    with session_scope() as session:
        a = session.get(Item, id_a)
        b = session.get(Item, id_b)

        if a is None:
            _fail(f"Item {id_a} not found.")
        if b is None:
            _fail(f"Item {id_b} not found.")

        score_val, cos_sim, div = connection_score(
            list(a.embedding),
            list(b.embedding),
            dict(a.concept_dist),
            dict(b.concept_dist),
        )

    _console.print(f"[bold]cosine_sim:[/]          {cos_sim:.6f}")
    _console.print(f"[bold]concept_divergence:[/]  {div:.6f}")
    _console.print(f"[bold]score:[/]               {score_val:.6f}")
    _console.print(f"  = {cos_sim:.6f} \u00d7 {div:.6f}")


@app.command()
def unpause(
    note: str = typer.Argument(help="Post-mortem note explaining what broke and how it was fixed."),
) -> None:
    """Unpause the system after a failed honesty check.
    
    The user writes a short post-mortem explaining why the metrics fell to zero.
    This logs the note and restores normal real-time and daily-digest operation.
    """
    from second_brain.db.models import WeeklyCheck
    from second_brain.db.session import session_scope
    from sqlalchemy import select

    with session_scope() as session:
        # Find the most recent paused check
        stmt = select(WeeklyCheck).order_by(WeeklyCheck.created_at.desc()).limit(1)
        check = session.execute(stmt).scalar_one_or_none()
        
        if not check or not check.paused:
            _console.print("[yellow]System is not currently paused.[/]")
            return
            
        check.paused = False
        check.note = note
        session.commit()
        
    _console.print("[bold green]System unpaused![/] Normal operations resumed.")


@app.command()
def bootstrap(
    directory: str = typer.Argument(help="Path to the directory containing text or markdown files."),
) -> None:
    """Ingest existing notes into the Second Brain.
    
    Scans the given directory recursively for .txt and .md files.
    Each file's contents are processed as a text message, embedded,
    and assigned concepts. Uses the file path hash to prevent duplicates.
    """
    import hashlib
    from pathlib import Path
    from second_brain.services.capture import process_text_message
    from second_brain.db.session import session_scope

    dir_path = Path(directory)
    if not dir_path.is_dir():
        _fail(f"Directory not found: {directory}")

    files = list(dir_path.rglob("*.txt")) + list(dir_path.rglob("*.md"))
    if not files:
        _console.print(f"[yellow]No .txt or .md files found in {directory}[/]")
        return

    _console.print(f"Found {len(files)} files to bootstrap. Processing...")
    
    success_count = 0
    skipped_count = 0
    
    with session_scope() as session:
        for fpath in files:
            try:
                content = fpath.read_text(encoding="utf-8").strip()
                if not content:
                    continue
                    
                # Generate a stable pseudo-SID based on the file path
                # so re-running bootstrap is idempotent.
                path_hash = hashlib.sha256(str(fpath.absolute()).encode()).hexdigest()
                pseudo_sid = f"bootstrap_{path_hash[:20]}"
                
                # We can't use a standard DB constraint cleanly here without a try/except,
                # but we can check if it exists.
                from second_brain.db.models import Item
                from sqlalchemy import select
                exists = session.execute(
                    select(Item).where(Item.twilio_message_sid == pseudo_sid)
                ).scalar_one_or_none()
                
                if exists:
                    skipped_count += 1
                    continue
                
                # Mock process text message
                process_text_message(
                    text=content,
                    twilio_message_sid=pseudo_sid,
                    session=session,
                    source="backfill"
                )
                success_count += 1
                
            except Exception as e:
                _console.print(f"[red]Failed to process {fpath.name}:[/] {e}")
                session.rollback()

    _console.print(
        f"[bold green]Bootstrap complete![/] "
        f"{success_count} files ingested, {skipped_count} skipped (already exist)."
    )


@app.command()
def digest() -> None:
    """Manually invoke the 08:30 daily digest for today."""
    from second_brain.services.digest import run_daily_digest
    from second_brain.db.session import session_scope

    _console.print("Triggering daily digest manually...")
    try:
        with session_scope() as session:
            run_daily_digest(session)
        _console.print("[bold green]Digest generated successfully.[/]")
    except Exception as e:
        _fail(f"Failed to generate digest: {e}")


@app.command("calibrate-threshold")
def calibrate_threshold() -> None:
    """Pull labeled shadow data, print distributions, and recommend tau_high."""
    import statistics
    from sqlalchemy import select
    from second_brain.db.models import Surfacing
    from second_brain.db.session import session_scope

    _console.print("Calibrating tau_high threshold from shadow data...")
    with session_scope() as session:
        stmt = select(Surfacing).where(
            Surfacing.shadow_mode == True,
            Surfacing.verdict.is_not(None),
            Surfacing.verdict != "pending"
        )
        surfacings = session.execute(stmt).scalars().all()
        
    if not surfacings:
        _console.print("[yellow]No labeled shadow data found.[/]")
        return
        
    positives = [s.score for s in surfacings if s.verdict == "non_trivial" and s.score is not None]
    negatives = [s.score for s in surfacings if s.verdict in ("trivial", "wrong") and s.score is not None]

    _console.print(f"Found {len(positives)} positives and {len(negatives)} negatives.")
    
    if positives:
        _console.print(f"[green]Positive scores:[/] mean={statistics.mean(positives):.4f}, min={min(positives):.4f}, max={max(positives):.4f}")
    if negatives:
        _console.print(f"[red]Negative scores:[/] mean={statistics.mean(negatives):.4f}, min={min(negatives):.4f}, max={max(negatives):.4f}")

    if positives and negatives:
        recommended_tau = max(negatives)
        _console.print(f"\n[bold]Recommended tau_high cutoff:[/] > {recommended_tau:.4f} (to exclude all observed negatives)")
    elif negatives:
        _console.print(f"\n[bold]Recommended tau_high cutoff:[/] > {max(negatives):.4f}")
    else:
        _console.print("\n[yellow]Not enough mixed data to recommend a cutoff.[/]")


def _ping_sql() -> TextClause:
    """Return a trivial SELECT 1 clause for the connection ping.

    Factored out to keep the health() function readable and to avoid importing
    SQLAlchemy's `text` at module level where only this one call-site needs it.
    """

    return text("SELECT 1")


if __name__ == "__main__":
    app()
