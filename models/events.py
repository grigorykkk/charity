from models.organizations import Organization

class Event:
    def __init__(self, id: int, organization: Organization, title: str, description: str, event_date: str, location: str):
        self.id = id
        self.organization = organization
        self.title = title
        self.description = description
        self.event_date = event_date
        self.location = location

    @property
    def info(self) -> str:
        org_name = self.organization.name if self.organization else "Без организации"
        return f"{self.title} ({self.event_date}) - {org_name}"

    def __str__(self):
        return self.info

def add_event(events, organization, title, description, event_date, location):
    next_id = max([e.id for e in events], default=0) + 1
    new_event = Event(next_id, organization, title, description, event_date, location)
    events.append(new_event)
    return new_event

def find_event_by_id(events, event_id):
    for event in events:
        if event.id == event_id:
            return event
    return None

def find_events(events, query):
    query_lower = query.lower()
    return [e for e in events if query_lower in e.title.lower() or query_lower in e.location.lower()]
