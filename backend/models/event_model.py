from backend.Database.connection import get_connection
import uuid

class EventModel:
    def add_event(self, user_id, title, description, start, end, location="", source="manual"):
        """Add a new event to the database"""
        conn = get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            event_id = str(uuid.uuid4())[:20]  # Generate unique EventID
            query = """
                INSERT INTO events (
                    EventID, UserID, Title, Description, 
                    EventStart, EventEnd, Location, Source
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(query, (
                event_id, user_id, title, description, 
                start, end, location, source
            ))
            conn.commit()
            return True
        except Exception as e:
            print("Add Event failed:", e)
            return False
        finally:
            cursor.close()
            conn.close()

    def get_events_by_user_and_date(self, user_id, date):
        """Get all events for a specific user on a specific date"""
        conn = get_connection()
        if not conn:
            return []
        
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT EventID, Title, EventStart, EventEnd, Location, Description
                FROM events
                WHERE UserID = %s AND DATE(EventStart) = %s
                ORDER BY EventStart
            """
            cursor.execute(query, (user_id, date))
            return cursor.fetchall()
        except Exception as e:
            print("Fetch events failed:", e)
            return []
        finally:
            cursor.close()
            conn.close()

    def get_event_by_id(self, event_id):
        """Get a single event by EventID"""
        conn = get_connection()
        if not conn:
            return None
        
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT EventID, UserID, Title, Description, 
                       EventStart, EventEnd, Location, Source
                FROM events
                WHERE EventID = %s
            """
            cursor.execute(query, (event_id,))
            return cursor.fetchone()
        except Exception as e:
            print("Fetch event failed:", e)
            return None
        finally:
            cursor.close()
            conn.close()

    def update_event(self, event_id, title, description, start, end, location):
        """Update an existing event"""
        conn = get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            query = """
                UPDATE events
                SET Title = %s, Description = %s, 
                    EventStart = %s, EventEnd = %s, Location = %s
                WHERE EventID = %s
            """
            cursor.execute(query, (
                title, description, start, end, location, event_id
            ))
            conn.commit()
            return cursor.rowcount > 0  # Returns True if row was updated
        except Exception as e:
            print("Update Event failed:", e)
            return False
        finally:
            cursor.close()
            conn.close()

    def delete_event(self, event_id):
        """Delete an event by EventID"""
        conn = get_connection()
        if not conn:
            return False
        
        cursor = conn.cursor()
        try:
            query = "DELETE FROM events WHERE EventID = %s"
            cursor.execute(query, (event_id,))
            conn.commit()
            return cursor.rowcount > 0  # Returns True if row was deleted
        except Exception as e:
            print("Delete Event failed:", e)
            return False
        finally:
            cursor.close()
            conn.close()

    def get_all_events_by_user(self, user_id):
        """Get all events for a user (for highlighting calendar)"""
        conn = get_connection()
        if not conn:
            return []
        
        cursor = conn.cursor(dictionary=True)
        try:
            query = """
                SELECT EventID, Title, EventStart, EventEnd, Location
                FROM events
                WHERE UserID = %s
                ORDER BY EventStart
            """
            cursor.execute(query, (user_id,))
            return cursor.fetchall()
        except Exception as e:
            print("Fetch all events failed:", e)
            return []
        finally:
            cursor.close()
            conn.close()