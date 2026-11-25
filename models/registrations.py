from models.events import Event
from models.users import User

class Registration:
    def __init__(self, id: int, event: Event, user: User, registration_date: str, is_cancelled: bool = False):
        self.id = id
        self.event = event
        self.user = user
        self.registration_date = registration_date
        self.is_cancelled = is_cancelled

    def cancel(self):
        self.is_cancelled = True

    @property
    def status_str(self) -> str:
        return "отменено" if self.is_cancelled else "активно"

    def __str__(self):
        event_title = self.event.title if self.event else "Мероприятие"
        return f"Регистрация №{self.id} на '{event_title}' ({self.status_str})"

def create_registration(registrations, event, user, registration_date):
    for r in registrations:
        if r.event.id == event.id and r.user.id == user.id and not r.is_cancelled:
            return None
    next_id = max([r.id for r in registrations], default=0) + 1
    new_reg = Registration(next_id, event, user, registration_date, False)
    registrations.append(new_reg)
    return new_reg

def find_registration_by_id(registrations, reg_id):
    for reg in registrations:
        if reg.id == reg_id:
            return reg
    return None

def cancel_registration(registrations, reg_id):
    reg = find_registration_by_id(registrations, reg_id)
    if reg:
        reg.cancel()
        return True
    return False

def is_event_available(registrations, event, check_date):
    for reg in registrations:
        if reg.event and reg.event.id == event.id and reg.registration_date == str(check_date) and not reg.is_cancelled:
            return False
    return True
