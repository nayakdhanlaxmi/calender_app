from backend.models.event_model import EventModel

model = EventModel()

events = model.get_events_by_user("U001")

print("Your Events:")
for event in events:
    print("----------------")
    print("Title:", event["Title"])
    print("Start:", event["EventStart"])
    print("End:", event["EventEnd"])
    print("Location:", event["Location"])
