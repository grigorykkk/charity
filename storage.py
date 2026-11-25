import json
import os
from models.organizations import Organization
from models.events import Event
from models.users import User
from models.registrations import Registration

BASE_DIR = os.path.dirname(__file__)

def get_path(filename):
    if os.path.isabs(filename):
        return filename
    return os.path.join(BASE_DIR, filename)

def load_organizations(filename="data/organizations.json"):
    filepath = get_path(filename)
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    return [Organization(**item) for item in data]

def save_organizations(organizations, filename="data/organizations.json"):
    filepath = get_path(filename)
    data = [{"id": o.id, "name": o.name, "description": o.description, "contact_email": o.contact_email} for o in organizations]
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_events(filename="data/events.json", orgs=None):
    filepath = get_path(filename)
    if orgs is None:
        orgs = load_organizations()
    org_dict = {o.id: o for o in orgs}
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    events = []
    for item in data:
        org = org_dict.get(item["organization_id"])
        events.append(Event(
            id=item["id"],
            organization=org,
            title=item["title"],
            description=item["description"],
            event_date=item["event_date"],
            location=item["location"]
        ))
    return events

def save_events(events, filename="data/events.json"):
    filepath = get_path(filename)
    data = []
    for e in events:
        data.append({
            "id": e.id,
            "organization_id": e.organization.id if e.organization else None,
            "title": e.title,
            "description": e.description,
            "event_date": e.event_date,
            "location": e.location
        })
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_users(filename="data/users.json"):
    filepath = get_path(filename)
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    return [User(**item) for item in data]

def save_users(users, filename="data/users.json"):
    filepath = get_path(filename)
    data = [{"id": u.id, "name": u.name, "email": u.email} for u in users]
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_registrations(filename="data/registrations.json", events=None, users=None):
    filepath = get_path(filename)
    if events is None:
        events = load_events()
    if users is None:
        users = load_users()
    event_dict = {e.id: e for e in events}
    user_dict = {u.id: u for u in users}
    with open(filepath, encoding="utf-8") as f:
        data = json.load(f)
    regs = []
    for item in data:
        event = event_dict.get(item["event_id"])
        user = user_dict.get(item["user_id"])
        if event is None or user is None:
            raise ValueError("Не найден связанный объект для регистрации")
        regs.append(Registration(
            id=item["id"],
            event=event,
            user=user,
            registration_date=item["registration_date"],
            is_cancelled=bool(item["is_cancelled"])
        ))
    return regs

def save_registrations(registrations, filename="data/registrations.json"):
    filepath = get_path(filename)
    data = []
    for r in registrations:
        data.append({
            "id": r.id,
            "event_id": r.event.id if r.event else None,
            "user_id": r.user.id if r.user else None,
            "registration_date": r.registration_date,
            "is_cancelled": int(r.is_cancelled)
        })
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
