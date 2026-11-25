from models.organizations import Organization
from models.events import Event, add_event, find_event_by_id, find_events
from storage import load_events, save_events

def test_event_creation_and_info():
    org = Organization(1, "Тест Фонд", "Описание", "test@org.ru")
    event = Event(1, org, "Тест Субботник", "Детали", "2026-05-01", "Парк")
    assert event.id == 1
    assert event.title == "Тест Субботник"
    assert "Тест Субботник" in event.info
    assert str(event) == event.info

def test_add_event():
    org = Organization(1, "Фонд", "Описание", "email@test.com")
    events = [Event(1, org, "Акция 1", "Детали", "2026-05-01", "Город")]
    new_event = add_event(events, org, "Акция 2", "Детали", "2026-05-02", "Центр")
    assert new_event.id == 2
    assert len(events) == 2

def test_find_events():
    org = Organization(1, "Фонд", "Описание", "email@test.com")
    events = [
        Event(1, org, "Экологический субботник", "Описание", "2026-05-15", "Парк"),
        Event(2, org, "Марафон добра", "Описание", "2026-06-01", "Набережная")
    ]
    assert len(find_events(events, "субботник")) == 1
    assert find_event_by_id(events, 2).title == "Марафон добра"
    assert find_event_by_id(events, 999) is None

def test_save_and_load_events(tmp_path):
    p = tmp_path / "events.json"
    org = Organization(1, "Фонд", "Описание", "email@test.com")
    events = [Event(1, org, "Акция", "Детали", "2026-05-01", "Город")]
    save_events(events, str(p))
    loaded = load_events(str(p), [org])
    assert loaded[0].title == "Акция"
    assert loaded[0].organization.name == "Фонд"
