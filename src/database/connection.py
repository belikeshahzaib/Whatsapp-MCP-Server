import sqlite3
from pathlib import Path

# Locate our project directories
DATABASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = DATABASE_DIR.parent.parent

# Database Location
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "whatsapp.db"

# SQL schema location
SCHEMA_PATH = DATABASE_DIR / "schema.sql"

def get_connection():
    """Create a connection to our SQLite database."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    # Return rows that can be accessed by column name
    connection.row_factory = sqlite3.Row

    return connection

def initialize_database():
    """Create database tables using schema.sql"""

    connection = get_connection()
    try:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
            schema = file.read()

        connection.executescript(schema)

    finally:
        connection.close()

if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully")