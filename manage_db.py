# manage_db.py
from app import create_app, db
from app.models import Source
import click

app = create_app()

@click.group()
def cli():
    """Command-line DB manager for DarkWeb Intelligence project."""
    pass

@cli.command("create")
def create():
    """Create all database tables."""
    with app.app_context():
        db.create_all()
        print("✅ Database and tables created successfully!")

@cli.command("drop")
def drop():
    """Drop all database tables."""
    with app.app_context():
        db.drop_all()
        print("🗑️ Tables dropped successfully!")

@cli.command("seed")
def seed():
    """Insert sample data."""
    with app.app_context():
        demo = Source(name="Synthetic Demo Source", url="local://synthetic")
        db.session.add(demo)
        db.session.commit()
        print("✅ Sample sources inserted!")

@cli.command("show")
def show():
    """Display all sources in DB."""
    with app.app_context():
        for s in Source.query.all():
            print(f"[{s.id}] {s.name} – {s.url}")

if __name__ == "__main__":
    cli()
