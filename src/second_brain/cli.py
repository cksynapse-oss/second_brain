"""CLI for Second Brain v1."""

import typer

app = typer.Typer(help="Second Brain v1 CLI")


@app.command()
def version() -> None:
    """Show version."""
    typer.echo("Second Brain v1.0.0")


@app.command()
def health() -> None:
    """Check database health and pgvector version."""
    from .db.session import get_engine, verify_pgvector
    
    try:
        engine = get_engine()
        with engine.connect() as conn:
            verify_pgvector(conn)
        typer.echo("✓ Database connection OK")
        typer.echo("✓ pgvector extension verified")
    except Exception as e:
        typer.echo(f"✗ Error: {e}", err=True)
        raise SystemExit(1)


if __name__ == "__main__":
    app()
