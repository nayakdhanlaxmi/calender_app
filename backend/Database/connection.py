import mysql.connector
from mysql.connector import Error

def get_connection():
    """
    Establishes connection to MySQL database.
    Returns connection object or None if connection fails.
    """
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="WJ28@krhps",
            database="calendarapp",
            autocommit=False
        )
        return connection
    except Error as e:
        print(f"❌ Database Connection Error: {e}")
        return None

def test_connection():
    """
    Test if database connection is working.
    Returns (success: bool, message: str)
    """
    try:
        conn = get_connection()
        if conn and conn.is_connected():
            info = conn.get_server_info()
            conn.close()
            return True, f"MySQL Server version: {info}"
        else:
            return False, "Could not establish connection"
    except Error as e:
        return False, str(e)