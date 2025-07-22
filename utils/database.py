import psycopg2
import os

def get_connection():
    return psycopg2.connect(
        dbname=os.environ.get("PGDATABASE"),
        user=os.environ.get("PGUSER"),
        password=os.environ.get("PGPASSWORD"),
        host=os.environ.get("PGHOST"),
        port=os.environ.get("PGPORT")
    )

# Removed init_db (handled manually in production)

def add_subscriber(email, country, city, timezone):
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute(
            'INSERT INTO subscribers (email, country, city, timezone) VALUES (%s, %s, %s, %s)',
            (email, country, city, timezone)
        )
        conn.commit()
        return True
    except psycopg2.IntegrityError:
        conn.rollback()
        return False  # Email already exists
    finally:
        c.close()
        conn.close()
    
def get_all_emails():
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT email FROM subscribers')
    emails = [row[0] for row in c.fetchall()]
    c.close()
    conn.close()
    return emails