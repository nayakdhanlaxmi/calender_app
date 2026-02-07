from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QHBoxLayout, QCheckBox, QApplication
)
from PyQt6.QtCore import Qt, QPropertyAnimation
from PyQt6.QtGui import QFont
from backend.Controllers.login_controller import LoginController


class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.controller = LoginController()
        self.user = None
        self.dark_mode = False

        self.setWindowTitle("Calendar App - Login")
        self.setModal(True)
        self.setFixedSize(480, 580)

        self.setup_ui()
        self.apply_light_theme()

    def setup_ui(self):
        # Main layout with controlled margins
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(50, 50, 50, 40)
        self.layout.setSpacing(0)

        # ========== HEADER SECTION ==========
        title = QLabel("Calendar Application")
        title.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(title)

        self.layout.addSpacing(10)

        subtitle = QLabel("Login to continue")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(subtitle)

        self.layout.addSpacing(35)

        # ========== USERNAME SECTION ==========
        user_label = QLabel("Username")
        user_label.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        self.layout.addWidget(user_label)
        
        self.layout.addSpacing(8)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setFont(QFont("Segoe UI", 10))
        self.username_input.setFixedHeight(48)
        self.layout.addWidget(self.username_input)

        self.layout.addSpacing(20)

        # ========== PASSWORD SECTION ==========
        pass_label = QLabel("Password")
        pass_label.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        self.layout.addWidget(pass_label)
        
        self.layout.addSpacing(8)

        # Password input with eye toggle
        pass_container = QHBoxLayout()
        pass_container.setSpacing(10)
        pass_container.setContentsMargins(0, 0, 0, 0)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setFont(QFont("Segoe UI", 10))
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setFixedHeight(48)
        self.password_input.returnPressed.connect(self.login)

        self.toggle_btn = QPushButton("👁")
        self.toggle_btn.setFont(QFont("Segoe UI", 14))
        self.toggle_btn.setFixedSize(48, 48)
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.clicked.connect(self.toggle_password)

        pass_container.addWidget(self.password_input)
        pass_container.addWidget(self.toggle_btn)
        
        self.layout.addLayout(pass_container)

        self.layout.addSpacing(15)

        # ========== REMEMBER ME ==========
        self.remember = QCheckBox("Remember me")
        self.remember.setFont(QFont("Segoe UI", 10))
        self.layout.addWidget(self.remember)

        self.layout.addSpacing(25)

        # ========== LOGIN BUTTON ==========
        self.login_btn = QPushButton("Login")
        self.login_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.login_btn.setFixedHeight(52)
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.clicked.connect(self.login)
        self.layout.addWidget(self.login_btn)

        self.layout.addSpacing(18)

        # ========== FORGOT PASSWORD ==========
        forgot = QLabel("<a href='#' style='text-decoration: none;'>Forgot password?</a>")
        forgot.setFont(QFont("Segoe UI", 10))
        forgot.setAlignment(Qt.AlignmentFlag.AlignCenter)
        forgot.setCursor(Qt.CursorShape.PointingHandCursor)
        forgot.setOpenExternalLinks(False)
        self.layout.addWidget(forgot)

        self.layout.addSpacing(20)

        # ========== DARK MODE TOGGLE ==========
        self.dark_toggle = QPushButton("🌙  Dark mode")
        self.dark_toggle.setFont(QFont("Segoe UI", 11))
        self.dark_toggle.setFixedHeight(50)
        self.dark_toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        self.dark_toggle.clicked.connect(self.toggle_theme)
        self.layout.addWidget(self.dark_toggle)

        self.layout.addSpacing(15)

        # ========== STATUS MESSAGE ==========
        self.status = QLabel("")
        self.status.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setMinimumHeight(35)
        self.status.setWordWrap(True)
        self.layout.addWidget(self.status)

        self.layout.addStretch()
        
        # Set initial focus
        self.username_input.setFocus()

    # ==================== THEMES ====================
    def apply_light_theme(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }
            
            QLabel {
                color: #1F1F1F;
            }
            
            QLineEdit {
                background-color: #FFFFFF;
                color: #1F1F1F;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 11pt;
            }
            
            QLineEdit:focus {
                border: 2px solid #1A73E8;
                background-color: #F8F9FA;
            }
            
            QPushButton {
                background-color: #1A73E8;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 14px;
                font-weight: bold;
            }
            
            QPushButton:hover {
                background-color: #1765CC;
            }
            
            QPushButton:pressed {
                background-color: #1557B0;
            }
            
            QCheckBox {
                color: #5F6368;
                spacing: 10px;
            }
            
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #DADCE0;
                border-radius: 4px;
                background-color: white;
            }
            
            QCheckBox::indicator:checked {
                background-color: #1A73E8;
                border-color: #1A73E8;
            }
        """)
        self.dark_toggle.setText("🌙  Dark mode")

    def apply_dark_theme(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1F1F1F;
            }
            
            QLabel {
                color: #E8EAED;
            }
            
            QLineEdit {
                background-color: #2D2D2D;
                color: #E8EAED;
                border: 2px solid #3C4043;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 11pt;
            }
            
            QLineEdit:focus {
                border: 2px solid #1A73E8;
                background-color: #353535;
            }
            
            QPushButton {
                background-color: #1A73E8;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 14px;
                font-weight: bold;
            }
            
            QPushButton:hover {
                background-color: #1765CC;
            }
            
            QPushButton:pressed {
                background-color: #1557B0;
            }
            
            QCheckBox {
                color: #9AA0A6;
                spacing: 10px;
            }
            
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #5F6368;
                border-radius: 4px;
                background-color: #2D2D2D;
            }
            
            QCheckBox::indicator:checked {
                background-color: #1A73E8;
                border-color: #1A73E8;
            }
        """)
        self.dark_toggle.setText("☀️  Light mode")

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_dark_theme() if self.dark_mode else self.apply_light_theme()

    # ==================== FUNCTIONALITY ====================
    def toggle_password(self):
        if self.password_input.echoMode() == QLineEdit.EchoMode.Password:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_btn.setText("🙈")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_btn.setText("👁")

    def login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        # Validation
        if not username or not password:
            self.status.setStyleSheet("color: #D32F2F; font-weight: bold;")
            self.status.setText("⚠️  Please enter both username and password")
            return

        # Show loading state
        self.status.setStyleSheet("color: #1A73E8; font-weight: bold;")
        self.status.setText("🔄  Signing in...")
        self.login_btn.setEnabled(False)
        QApplication.processEvents()

        # Attempt login
        success, user = self.controller.login(username, password)

        if success:
            self.user = user
            self.status.setStyleSheet("color: #2E7D32; font-weight: bold;")
            self.status.setText(f"✅  Welcome, {user['Username']}!")
            self.animate_close()
        else:
            self.status.setStyleSheet("color: #D32F2F; font-weight: bold;")
            self.status.setText("❌  Invalid username or password")
            self.password_input.clear()
            self.password_input.setFocus()
            self.login_btn.setEnabled(True)

    def animate_close(self):
        """Smooth fade-out animation before closing"""
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(400)
        self.anim.setStartValue(1.0)
        self.anim.setEndValue(0.0)
        self.anim.finished.connect(self.accept)
        self.anim.start()

    def get_user(self):
        """Return the logged-in user data"""
        return self.user

