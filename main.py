import sys
from PyQt6.QtWidgets import QApplication
from frontend.login_dialog import LoginDialog
from frontend.main import CalendarApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Show login dialog
    login_dialog = LoginDialog()
    
    if login_dialog.exec():
        # Login successful - get user data
        user = login_dialog.get_user()
        
        if user:
            # Open main calendar window
            window = CalendarApp(user)
            window.show()
            sys.exit(app.exec())
        else:
            # Login failed or cancelled
            sys.exit(0)
    else:
        # User cancelled login
        sys.exit(0)