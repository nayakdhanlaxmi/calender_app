from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                              QLineEdit, QTextEdit, QDateTimeEdit, QPushButton,
                              QFormLayout)
from PyQt6.QtCore import QDateTime
from datetime import datetime

class EventDialog(QDialog):
    def __init__(self, parent=None, event_data=None, selected_date=None):
        super().__init__(parent)
        
        self.event_data = event_data
        self.selected_date = selected_date
        
        # Set dialog title
        if event_data:
            self.setWindowTitle("Edit Event")
        else:
            self.setWindowTitle("Add New Event")
        
        self.setModal(True)
        self.resize(400, 350)
        
        self.setup_ui()
        
        # If editing, populate fields
        if event_data:
            self.populate_fields()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # Form layout for input fields
        form_layout = QFormLayout()
        
        # Title
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Enter event title")
        form_layout.addRow("Title:*", self.title_input)
        
        # Description
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Enter description (optional)")
        self.description_input.setMaximumHeight(80)
        form_layout.addRow("Description:", self.description_input)
        
        # Start DateTime
        self.start_datetime = QDateTimeEdit()
        self.start_datetime.setDisplayFormat("yyyy-MM-dd hh:mm AP")
        self.start_datetime.setCalendarPopup(True)
        
        # Set default start time
        if self.selected_date:
            default_start = datetime.combine(self.selected_date, datetime.min.time().replace(hour=9))
            self.start_datetime.setDateTime(QDateTime(default_start))
        else:
            self.start_datetime.setDateTime(QDateTime.currentDateTime())
        
        form_layout.addRow("Start Time:*", self.start_datetime)
        
        # End DateTime
        self.end_datetime = QDateTimeEdit()
        self.end_datetime.setDisplayFormat("yyyy-MM-dd hh:mm AP")
        self.end_datetime.setCalendarPopup(True)
        
        # Set default end time (1 hour after start)
        if self.selected_date:
            default_end = datetime.combine(self.selected_date, datetime.min.time().replace(hour=10))
            self.end_datetime.setDateTime(QDateTime(default_end))
        else:
            end_time = QDateTime.currentDateTime().addSecs(3600)  # +1 hour
            self.end_datetime.setDateTime(end_time)
        
        form_layout.addRow("End Time:*", self.end_datetime)
        
        # Location
        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("Enter location (optional)")
        form_layout.addRow("Location:", self.location_input)
        
        layout.addLayout(form_layout)
        
        # Required field note
        note_label = QLabel("* Required fields")
        note_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(note_label)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self.accept)
        self.save_button.setDefault(True)
        
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_button)
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def populate_fields(self):
        """Populate fields when editing an event"""
        if not self.event_data:
            return
        
        self.title_input.setText(self.event_data.get('Title', ''))
        self.description_input.setText(self.event_data.get('Description', ''))
        self.location_input.setText(self.event_data.get('Location', ''))
        
        # Set start time
        start = self.event_data.get('EventStart')
        if start:
            if isinstance(start, str):
                start = datetime.strptime(start, "%Y-%m-%d %H:%M:%S")
            self.start_datetime.setDateTime(QDateTime(start))
        
        # Set end time
        end = self.event_data.get('EventEnd')
        if end:
            if isinstance(end, str):
                end = datetime.strptime(end, "%Y-%m-%d %H:%M:%S")
            self.end_datetime.setDateTime(QDateTime(end))
    
    def get_event_data(self):
        """Return the event data from the form"""
        return {
            'title': self.title_input.text().strip(),
            'description': self.description_input.toPlainText().strip(),
            'start': self.start_datetime.dateTime().toPyDateTime(),
            'end': self.end_datetime.dateTime().toPyDateTime(),
            'location': self.location_input.text().strip()
        }
    
    def validate(self):
        """Validate the form data with detailed error messages"""
        data = self.get_event_data()
        
        # Check title
        if not data['title']:
            return False, "❌ Title is required and cannot be empty"
        
        if len(data['title']) > 50:
            return False, "❌ Title must be 50 characters or less"
        
        # Check description length
        if len(data['description']) > 200:
            return False, "❌ Description must be 200 characters or less"
        
        # Check location length
        if len(data['location']) > 50:
            return False, "❌ Location must be 50 characters or less"
        
        # Check time logic
        if data['start'] >= data['end']:
            return False, "❌ End time must be after start time"
        
        # Check if event is too long (more than 24 hours)
        duration = data['end'] - data['start']
        if duration.total_seconds() > 86400:  # 24 hours in seconds
            return False, "⚠️ Event duration exceeds 24 hours. Please verify the times."
        
        # Check if event is in the past
        if data['start'] < datetime.now():
            # Allow but warn
            pass  # You can add a warning here if needed
        
        return True, "✅ Validation successful"