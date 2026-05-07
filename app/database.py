import sqlite3

conn = sqlite3.connect('database/automation.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS email_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipient TEXT,
    subject TEXT,
    status TEXT,
    sent_at TEXT
)
''')

conn.commit()
conn.close()