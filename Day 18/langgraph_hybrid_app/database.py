import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "company.db")

def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY,
        name TEXT,
        department TEXT,
        salary INTEGER,
        experience INTEGER
    )
    """)

    cursor.execute("DELETE FROM employees")
    cursor.executemany(
        "INSERT INTO employees VALUES (?, ?, ?, ?, ?)",
        [
            (1, "Rahul", "IT", 60000, 5),
            (2, "Priya", "HR", 45000, 3),
            (3, "Arun", "IT", 75000, 7),
            (4, "Sneha", "Finance", 50000, 4),
            (5, "Kiran", "IT", 55000, 2),
        ],
    )

    conn.commit()
    conn.close()
    print(f"Database created: {DB_PATH}")

if __name__ == "__main__":
    create_database()
