import mysql.connector
from mysql.connector import Error

def test_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="WJ28@krhps",
            database="calendarapp"
        )

        if connection.is_connected():
            print("✅ Connection successful!")
            print("MySQL Server version:", connection.get_server_info())

    except Error as e:
        print("❌ Error while connecting to MySQL:", e)

    finally:
        if 'connection' in locals() and connection.is_connected():
            connection.close()
            print("🔌 Connection closed.")

if __name__ == "__main__":
    test_connection()
