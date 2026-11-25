import json
import os
from db.database import get_connection

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

def load_json(filename):
    filepath = os.path.join(BASE_DIR, "data", filename)
    with open(filepath, encoding="utf-8") as file:
        return json.load(file)

def import_organizations(conn):
    orgs = load_json("organizations.json")
    conn.executemany(
        "INSERT OR REPLACE INTO organizations (id, name, description, contact_email) VALUES (?, ?, ?, ?)",
        [(o["id"], o["name"], o["description"], o["contact_email"]) for o in orgs]
    )

def import_events(conn):
    events = load_json("events.json")
    conn.executemany(
        "INSERT OR REPLACE INTO events (id, organization_id, title, description, event_date, location) VALUES (?, ?, ?, ?, ?, ?)",
        [(e["id"], e["organization_id"], e["title"], e["description"], e["event_date"], e["location"]) for e in events]
    )

def import_users(conn):
    users = load_json("users.json")
    conn.executemany(
        "INSERT OR REPLACE INTO users (id, name, email) VALUES (?, ?, ?)",
        [(u["id"], u["name"], u["email"]) for u in users]
    )

def import_registrations(conn):
    regs = load_json("registrations.json")
    conn.executemany(
        "INSERT OR REPLACE INTO registrations (id, event_id, user_id, registration_date, is_cancelled) VALUES (?, ?, ?, ?, ?)",
        [(r["id"], r["event_id"], r["user_id"], r["registration_date"], int(r["is_cancelled"])) for r in regs]
    )

def main():
    conn = get_connection()
    try:
        import_organizations(conn)
        import_events(conn)
        import_users(conn)
        import_registrations(conn)
        conn.commit()
        print("Импорт данных успешно завершен!")
    except Exception as e:
        conn.rollback()
        print(f"Ошибка при импорте: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    main()
