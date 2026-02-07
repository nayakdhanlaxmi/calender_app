from backend.Database.connection import get_connection

class UserModel:

    def verify_user(self, username, password):
        conn = get_connection()
        if conn is None:
            return None

        cursor = conn.cursor(dictionary=True)

        try:
            query = """
            SELECT UserID, Username, Email
            FROM user
            WHERE Username = %s AND PasswordHash = %s
            """
            cursor.execute(query, (username, password))
            user = cursor.fetchone()
            return user   # ✅ DICTIONARY

        except Exception as e:
            print("Login query failed:", e)
            return None

        finally:
            cursor.close()
            conn.close()
