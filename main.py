from storage import load_events, load_organizations, save_events
from models.events import add_event

def main():
    print("=== Сервис поиска благотворительных мероприятий ===")
    orgs = load_organizations()
    events = load_events(orgs=orgs)
    print(f"Текущее количество мероприятий: {len(events)}")
    for e in events:
        print(f"- [{e.id}] {e.info}")

    print("\nДобавление нового тестового мероприятия...")
    if orgs:
        new_e = add_event(events, orgs[0], "Новая благотворительная ярмарка", "Сбор средств", "2026-08-01", "Центральная площадь")
        save_events(events)
        print(f"Успешно создано: {new_e.title} (ID: {new_e.id})")

if __name__ == "__main__":
    main()
