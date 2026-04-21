"""Second Brain v1 command-line interface.

Entry point: `sb` (defined in pyproject.toml `[project.scripts]`).

Today this has one command: `health`. It proves the full config + DB + pgvector
stack loads and responds. Future PRs will add:
  - `concepts reload` (PR 2)   — re-embed changed concept prototypes
  - `score` (PR 2)             — dry-run scoring on two items
  - `digest` (PR 4)            — manually invoke the 08:30 digest for a date
  - `calibrate-threshold` (PR 6)   — set tau_high from labeled shadow data

We intentionally do NOT register placeholder commands that raise
NotImplementedError. An empty CLI is honest; a CLI full of stubs lies to
callers.
"""

from __future__ import annotations

import sys
from typing import NoReturn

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


def _ping_sql() -> TextClause:
    """Return a trivial SELECT 1 clause for the connection ping.

    Factored out to keep the health() function readable and to avoid importing
    SQLAlchemy's `text` at module level where only this one call-site needs it.
    """

    return text("SELECT 1")


if __name__ == "__main__":
    app()
