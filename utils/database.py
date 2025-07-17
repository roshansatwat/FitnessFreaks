import sqlite3

def init_db():
    conn = sqlite3.connect('newsletter.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS subscribers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            timezone TEXT
        )
    ''')
    conn.commit()
    conn.close()

def add_subscriber(email, timezone):
    conn = sqlite3.connect('newsletter.db')
    c = conn.cursor()
    try:
        c.execute('INSERT INTO subscribers (email, timezone) VALUES (?, ?)', (email, timezone))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Email already exists
    finally:
        conn.close()
    
def get_all_emails():
    conn = sqlite3.connect('newsletter.db')
    c = conn.cursor()
    c.execute('SELECT email FROM subscribers')
    emails = [row[0] for row in c.fetchall()]
    conn.close()
    return emails