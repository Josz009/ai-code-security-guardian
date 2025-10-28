"""Test fixture: Python SQL injection vulnerability."""

import sqlite3

def get_user_by_id(user_id):
    """Vulnerable: SQL injection via string formatting."""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # VULNERABLE: Direct string interpolation
    query = f"SELECT * FROM users WHERE id = {user_id}"
    cursor.execute(query)

    result = cursor.fetchone()
    conn.close()
    return result

def get_user_by_name(username):
    """Vulnerable: SQL injection via string concatenation."""
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # VULNERABLE: String concatenation
    cursor.execute("SELECT * FROM users WHERE name = '" + username + "'")

    return cursor.fetchone()
