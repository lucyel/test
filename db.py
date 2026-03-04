import sqlite3
import os

DB_FILE = 'cms.db'

def init_db():
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')
    
    # Create posts table
    cursor.execute('''
        CREATE TABLE posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            FOREIGN KEY (author_id) REFERENCES users (id)
        )
    ''')
    
    # Seed data
    users = [
        ('admin', 'admin123', 'admin'),
        ('guest', 'guest123', 'guest'),
        ('alice', 'alice123', 'guest'),
        ('bob', 'bob123', 'guest'),
        ('charlie', 'charlie123', 'guest')
    ]
    cursor.executemany('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', users)
    
    posts = [
        (1, 'Admin Confidential', 'This is a top-secret admin report.'),
        (2, 'Guest Public Note', 'Hello, this is my first post!'),
        (3, 'Alice Diary', 'Today I learned about BAC vulnerabilities.'),
        (4, 'Bob Private Key', 'This is a fake private key for testing.'),
        (5, 'Charlie Secrets', 'Charlie has some very secret things.')
    ]
    cursor.executemany('INSERT INTO posts (author_id, title, content) VALUES (?, ?, ?)', posts)
    
    conn.commit()
    conn.close()
    print("Database initialized.")

if __name__ == '__main__':
    init_db()
