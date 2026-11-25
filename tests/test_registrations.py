import pytest
from models.organizations import Organization
from models.events import Event
from models.users import User
from models.registrations import Registration, create_registration, cancel_registration, find_registration_by_id
from storage import load_registrations, save_registrations

ORG = Organization(1, "Фонд", "Описание", "test@test.ru")
EVENT = Event(1, ORG, "Субботник", "Описание", "2026-05-15", "Парк")
USER = User(1, "Иван", "ivan@example.com")

def test_registration_cancel():
    reg = Registration(1, EVENT, USER, "2026-05-01")
    assert not reg.is_cancelled
    assert "активно" in str(reg)
    reg.cancel()
    assert reg.is_cancelled
    assert "отменено" in str(reg)

def test_create_registration():
    regs = []
    first = create_registration(regs, EVENT, USER, "2026-05-01")
    assert first is not None and first.id == 1
    # Duplicate registration should return None
    assert create_registration(regs, EVENT, USER, "2026-05-01") is None

def test_find_and_cancel_registration():
    regs = [Registration(1, EVENT, USER, "2026-05-01")]
    assert find_registration_by_id(regs, 1) is regs[0]
    assert find_registration_by_id(regs, 999) is None
    assert cancel_registration(regs, 1) is True
    assert regs[0].is_cancelled

def test_save_and_load_registrations(tmp_path):
    p = tmp_path / "registrations.json"
    regs = [Registration(1, EVENT, USER, "2026-05-01")]
    save_registrations(regs, str(p))
    loaded = load_registrations(str(p), [EVENT], [USER])
    assert loaded[0].event.title == EVENT.title
    assert loaded[0].user.name == USER.name

def test_load_registrations_missing_event(tmp_path):
    p = tmp_path / "registrations.json"
    regs = [Registration(1, EVENT, USER, "2026-05-01")]
    save_registrations(regs, str(p))
    with pytest.raises(ValueError):
        load_registrations(str(p), [], [USER])
