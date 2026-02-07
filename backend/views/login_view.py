from backend.Controllers.login_controller import LoginController
from frontend.main import CalendarApp
import sys
from PyQt6.QtWidgets import QApplication

class LoginView:

    def __init__(self):
        self.controller = LoginController()

    def start(self):
        print("=== LOGIN PAGE ===")

        username = input("Enter Username: ")
        password = input("Enter Password: ")

        success, user = self.controller.login(username, password)

        if not success:
            print("Invalid username or password")
            return

        print(f"\nWelcome {user['Username']}")

        app = QApplication(sys.argv)
        window = CalendarApp(user)
        window.show()
        sys.exit(app.exec())
