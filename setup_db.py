#!/usr/bin/env python3
"""Initialize the database tables for the Reddit monitor app."""

from db.database import init_db, engine
from db.models import Base

if __name__ == "__main__":
    print("Creating database tables...")
    print(f"Database URL: {engine.url}")

    init_db()

    # List created tables
    print("\nTables created:")
    for table in Base.metadata.tables:
        print(f"  - {table}")

    print("\nDatabase setup complete!")
