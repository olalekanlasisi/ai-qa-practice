"""Create data/testdata.db with test data for the Sauce Demo app (https://www.saucedemo.com)."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "testdata.db"

USERS = [
    ("standard_user", "valid", "Logs in and behaves normally"),
    ("locked_out_user", "locked", "Login rejected with 'locked out' error"),
    ("problem_user", "valid", "Logs in; product images and some actions are broken"),
    ("performance_glitch_user", "valid", "Logs in after a noticeable delay"),
    ("error_user", "valid", "Logs in; some cart/checkout actions raise errors"),
    ("visual_user", "valid", "Logs in; visual/layout differences"),
]
PRODUCTS = [
    ("Sauce Labs Backpack", 29.99),
    ("Sauce Labs Bike Light", 9.99),
    ("Sauce Labs Bolt T-Shirt", 15.99),
    ("Sauce Labs Fleece Jacket", 49.99),
    ("Sauce Labs Onesie", 7.99),
    ("Test.allTheThings() T-Shirt (Red)", 15.99),
]

DB_PATH.parent.mkdir(parents=True, exist_ok=True)
DB_PATH.unlink(missing_ok=True)
with sqlite3.connect(DB_PATH) as conn:
    conn.executescript("""
        CREATE TABLE users (username TEXT PRIMARY KEY, account_state TEXT, expected_behavior TEXT);
        CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT UNIQUE, price REAL);
    """)
    conn.executemany("INSERT INTO users VALUES (?, ?, ?)", USERS)
    conn.executemany("INSERT INTO products (name, price) VALUES (?, ?)", PRODUCTS)
print(f"Seeded {DB_PATH}")
