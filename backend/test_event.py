from backend.models.event_model import EventModel

model = EventModel()

success = model.add_event(
    user_id="U01",  # Admin's UserID
    title="Admin Meeting",
    description="This is an admin event",
    start="2026-01-13 10:00:00",
    end="2026-01-13 11:00:00",
    location="Office"
)

print("✅ Event added successfully" if success else "❌ Failed to add event")
