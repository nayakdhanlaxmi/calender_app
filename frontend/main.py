import sys
import os

# Add project root to Python path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PyQt6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QCalendarWidget,
    QPushButton, QListWidget, QListWidgetItem, QTextEdit, QMessageBox, QInputDialog, QDialog, QFormLayout, QSpinBox, QDialogButtonBox,
    QDateTimeEdit, QComboBox, QGroupBox, QProgressDialog, QScrollArea)
from PyQt6.QtGui import QTextCharFormat, QColor, QFont
from PyQt6.QtCore import QDate, Qt, QTimer, QDateTime
from datetime import datetime, timedelta
import holidays
import pytz
import pycountry
from ics import Calendar
from backend.models.event_model import EventModel
from frontend.event_dialog import EventDialog
from frontend.icon import create_calendar_icon

class CollapsibleBox(QWidget):
    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.toggle_button = QPushButton(text=title)
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(True)
        self.toggle_button.setStyleSheet("""
            QPushButton {
                text-align: left;
                padding: 5px;
                border: 1px solid #ccc;
                background-color: #e0e0e0;
            }
            QPushButton:checked {
                background-color: #d0d0d0;
            }
        """)
        self.toggle_button.clicked.connect(self.on_toggle)

        self.content_area = QWidget()
        self.content_area.setMaximumHeight(16777215)
        self.content_area.setMinimumHeight(0)

        self.content_layout = QVBoxLayout()
        self.content_area.setLayout(self.content_layout)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.toggle_button)
        main_layout.addWidget(self.content_area)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

    def on_toggle(self):
        checked = self.toggle_button.isChecked()
        self.content_area.setVisible(checked)
        if checked:
            self.toggle_button.setText(self.toggle_button.text().replace("▶", "▼"))
        else:
            self.toggle_button.setText(self.toggle_button.text().replace("▼", "▶"))

class CalendarApp(QWidget):
    def __init__(self, user=None):
        super().__init__()
        
        # Store logged-in user
        if user:
            self.current_user_id = user["UserID"]
            self.current_username = user["Username"]
        else:
            # Default for testing (when running frontend directly)
            self.current_user_id = "U01"
            self.current_username = "admin"
        
        self.setWindowTitle(f"Multi-Country Calendar - {self.current_username}")
        self.setGeometry(150, 150, 1200, 700)

        self.setWindowIcon(create_calendar_icon())

        self.selected_date = datetime.now().date()
        
        # Initialize database event model
        self.event_model = EventModel()
        # Test database connection and show status
        self.db_connected = self.test_db_connection()

        # Main layout
        self.layout = QHBoxLayout()
        self.setLayout(self.layout)

        # Calendar widget setup
        self.calendar_widget = QCalendarWidget()
        self.calendar_widget.setGridVisible(True)
        self.calendar_widget.setVerticalHeaderFormat(QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader)
        self.calendar_widget.clicked.connect(self.date_clicked)
        self.calendar_widget.currentPageChanged.connect(lambda *_: self.hide_non_current_month_days())
        self.layout.addWidget(self.calendar_widget, 2)

        # Right panel layout with scroll area
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)

        # --- LIVE CURRENT TIME LABEL ---
        self.current_time_label = QLabel()
        self.current_time_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.current_time_label.setStyleSheet("padding: 5px; background-color: #e8f4f8;")
        right_layout.addWidget(self.current_time_label)

        # Timer to update current time every second
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_current_time)
        self.timer.start(1000)
        self.update_current_time()

        # === Country selector collapsible box ===
        self.country_box = CollapsibleBox("▼ Select Countries for Holidays:")
        right_layout.addWidget(self.country_box)

        self.country_selector = QListWidget()
        self.country_selector.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        self.country_selector.setMinimumHeight(100)
        self.country_selector.setMaximumHeight(150)
        self.country_box.content_layout.addWidget(self.country_selector)

        # Fixed country list to show at top
        self.fixed_countries = [
            ("IN", "India"),
            ("AE", "United Arab Emirates"),
            ("GB", "United Kingdom"),
            ("US", "United States"),
            ("CH", "Switzerland"),
            ("DE", "Germany"),
            ("JP", "Japan"),
        ]

        # Populate fixed + all other countries
        self.populate_countries()
        self.country_selector.itemSelectionChanged.connect(self.country_selection_changed)

        # === Reference Time Picker Group ===
        ref_group = QGroupBox("Reference Date-Time & Country (input time)")
        ref_layout = QVBoxLayout()

        time_row = QHBoxLayout()
        time_row.addWidget(QLabel("Pick Time:"))
        self.ref_datetime_edit = QDateTimeEdit(QDateTime.currentDateTime())
        self.ref_datetime_edit.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
        self.ref_datetime_edit.setCalendarPopup(True)
        self.ref_datetime_edit.dateTimeChanged.connect(self.update_converted_times)
        time_row.addWidget(self.ref_datetime_edit)
        ref_layout.addLayout(time_row)

        country_row = QHBoxLayout()
        country_row.addWidget(QLabel("Country:"))
        self.ref_country_combo = QComboBox()
        for code, name in self.fixed_countries:
            self.ref_country_combo.addItem(f"{name} ({code})", code)
        self.ref_country_combo.currentIndexChanged.connect(self.update_converted_times)
        country_row.addWidget(self.ref_country_combo)
        ref_layout.addLayout(country_row)

        ref_group.setLayout(ref_layout)
        right_layout.addWidget(ref_group)

        # === Converted times display ===
        converted_label = QLabel("Converted Times:")
        converted_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        right_layout.addWidget(converted_label)
        
        self.converted_times_label = QLabel()
        self.converted_times_label.setFont(QFont("Arial", 9))
        self.converted_times_label.setWordWrap(True)
        self.converted_times_label.setStyleSheet("padding: 5px; background-color: #f9f9f9; border: 1px solid #ddd;")
        self.converted_times_label.setMinimumHeight(60)
        right_layout.addWidget(self.converted_times_label)

        # === Import ICS Button ===
        self.import_button = QPushButton("📥 Import .ics File (Optional)")
        self.import_button.clicked.connect(self.import_ics)
        right_layout.addWidget(self.import_button)

        # === Holidays list collapsible box ===
        self.holidays_box = CollapsibleBox("▼ Holidays of Selected Countries")
        right_layout.addWidget(self.holidays_box)

        self.holidays_list = QListWidget()
        self.holidays_list.setMinimumHeight(100)
        self.holidays_list.setMaximumHeight(200)
        self.holidays_list.itemClicked.connect(self.holiday_item_clicked)
        self.holidays_box.content_layout.addWidget(self.holidays_list)

        # === Long weekends collapsible box ===
        self.long_weekends_box = CollapsibleBox("▼ Long Weekend Suggestions")
        right_layout.addWidget(self.long_weekends_box)

        self.long_weekends_list = QListWidget()
        self.long_weekends_list.setMinimumHeight(80)
        self.long_weekends_list.setMaximumHeight(150)
        self.long_weekends_box.content_layout.addWidget(self.long_weekends_list)

        # === Add/Edit/Delete event buttons ===
        btn_layout = QHBoxLayout()
        self.add_event_button = QPushButton("➕ Add Event")
        self.edit_event_button = QPushButton("✏️ Edit Event")
        self.delete_event_button = QPushButton("🗑️ Delete Event")

        self.add_event_button.clicked.connect(self.add_event)
        self.edit_event_button.clicked.connect(self.edit_event)
        self.delete_event_button.clicked.connect(self.delete_event)

        # Initially disable edit/delete until event selected
        self.edit_event_button.setEnabled(False)
        self.delete_event_button.setEnabled(False)

        btn_layout.addWidget(self.add_event_button)
        btn_layout.addWidget(self.edit_event_button)
        btn_layout.addWidget(self.delete_event_button)
        
        # Add spacing
        btn_layout.addStretch()
        
        # Help button
        self.help_button = QPushButton("❓ Help")
        self.help_button.clicked.connect(self.show_help)
        btn_layout.addWidget(self.help_button)

        right_layout.addLayout(btn_layout)

        # === Details text box ===
        details_label = QLabel("Event Details:")
        details_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        right_layout.addWidget(details_label)
        
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setMaximumHeight(100)
        right_layout.addWidget(self.details_text)

        # === Custom events list ===
        events_label = QLabel("Your Events on Selected Date:")
        events_label.setFont(QFont("Arial", 10, QFont.Weight.Bold))
        right_layout.addWidget(events_label)
        
        self.custom_events_list = QListWidget()
        self.custom_events_list.setMinimumHeight(100)
        self.custom_events_list.itemSelectionChanged.connect(self.custom_event_selection_changed)
        right_layout.addWidget(self.custom_events_list)

        # === Status Bar (at bottom) ===
        self.status_label = QLabel()
        self.status_label.setFont(QFont("Arial", 9))
        self.status_label.setStyleSheet("padding: 5px; background-color: #f0f0f0;")
        self.update_status_bar()
        right_layout.addWidget(self.status_label)

        # Add right panel to scroll area
        scroll = QScrollArea()
        scroll.setWidget(right_widget)
        scroll.setWidgetResizable(True)
        self.layout.addWidget(scroll, 3)

        # Variables to store data
        self.ics_calendar = None
        self.ics_events = []
        self.custom_events = {}
        self.combined_holidays = {}
        self.db_events_cache = []

        # === Setup keyboard shortcuts ===
        self.setup_shortcuts()
        
        # Load initial state with India selected by default
        self.country_selection_changed()
        
        # Load DB events for today on startup
        self.load_db_events()
        
        # Highlight all event dates on calendar
        self.highlight_db_events()

    def update_current_time(self):
        now = datetime.now()
        time_str = now.strftime("%I:%M:%S %p")
        date_str = now.strftime("%A, %B %d, %Y")
        self.current_time_label.setText(f"🕐 Current Local Time: {time_str} | {date_str}")

    def test_db_connection(self):
        """Test database connection on startup"""
        try:
            from backend.Database.connection import test_connection
            success, message = test_connection()
            return success
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False

    def update_status_bar(self):
        """Update status bar with connection info and event count"""
        if self.db_connected:
            db_status = "🟢 Database Connected"
            status_color = "#d4edda"
        else:
            db_status = "🔴 Database Disconnected"
            status_color = "#f8d7da"
    
        try:
            event_count = len(self.db_events_cache)
            event_text = f" | 📅 {event_count} Events"
        except:
            event_text = ""
    
        user_text = f" | 👤 {self.current_username}"
        
        status_text = f"{db_status}{user_text}{event_text}"
        self.status_label.setText(status_text)
        self.status_label.setStyleSheet(f"padding: 5px; background-color: {status_color};")

    def setup_shortcuts(self):
        """Setup keyboard shortcuts for common actions"""
        from PyQt6.QtGui import QShortcut, QKeySequence
    
        shortcut_new = QShortcut(QKeySequence("Ctrl+N"), self)
        shortcut_new.activated.connect(self.add_event)
    
        shortcut_edit = QShortcut(QKeySequence("Ctrl+E"), self)
        shortcut_edit.activated.connect(self.edit_event)
    
        shortcut_delete = QShortcut(QKeySequence("Delete"), self)
        shortcut_delete.activated.connect(self.delete_event)
    
        shortcut_refresh = QShortcut(QKeySequence("Ctrl+R"), self)
        shortcut_refresh.activated.connect(lambda: (self.load_db_events(), self.highlight_db_events()))
    
        shortcut_f5 = QShortcut(QKeySequence("F5"), self)
        shortcut_f5.activated.connect(lambda: (self.load_db_events(), self.highlight_db_events()))

    def show_loading(self, message="Loading...", duration=1000):
        """Show a loading indicator"""
        progress = QProgressDialog(message, None, 0, 0, self)
        progress.setWindowModality(Qt.WindowModality.WindowModal)
        progress.setMinimumDuration(duration)
        progress.setCancelButton(None)
        progress.setWindowTitle("Please Wait")
        return progress

    def show_help(self):
        """Show keyboard shortcuts and help"""
        help_text = """
<h2>📖 Calendar App - Keyboard Shortcuts</h2>

<h3>Event Management:</h3>
<ul>
<li><b>Ctrl+N</b> - Create new event</li>
<li><b>Ctrl+E</b> - Edit selected event</li>
<li><b>Delete</b> - Delete selected event</li>
</ul>

<h3>View & Navigation:</h3>
<ul>
<li><b>Ctrl+R</b> or <b>F5</b> - Refresh events</li>
<li><b>Click date</b> - View events for that date</li>
</ul>

<h3>Color Legend:</h3>
<ul>
<li>🔴 <b>Light Red</b> - Public Holidays</li>
<li>🟢 <b>Light Green</b> - ICS Imported Events</li>
<li>🟣 <b>Lavender</b> - Your Database Events</li>
</ul>

<h3>Features:</h3>
<ul>
<li>✅ Multi-country holiday support</li>
<li>✅ Timezone conversion</li>
<li>✅ Long weekend detection</li>
<li>✅ ICS file import</li>
<li>✅ MySQL database integration</li>
</ul>
        """
        
        msg = QMessageBox(self)
        msg.setWindowTitle("Help & Shortcuts")
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setText(help_text)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.exec()

    def populate_countries(self):
        self.country_selector.clear()

        fixed_codes = set()
        for code, name in self.fixed_countries:
            item = QListWidgetItem(name)
            item.setData(Qt.ItemDataRole.UserRole, code)
            self.country_selector.addItem(item)
            fixed_codes.add(code)
            if code == "IN":
                item.setSelected(True)

        all_countries = list(pycountry.countries)
        all_countries_sorted = sorted(all_countries, key=lambda c: c.name)

        for country in all_countries_sorted:
            if country.alpha_2 not in fixed_codes:
                item = QListWidgetItem(country.name)
                item.setData(Qt.ItemDataRole.UserRole, country.alpha_2)
                self.country_selector.addItem(item)
                
        for i in range(self.country_selector.count()):
            item = self.country_selector.item(i)
            if item.isSelected():
                self.country_selector.scrollToItem(item)
                break

    def get_selected_country_codes(self):
        return [item.data(Qt.ItemDataRole.UserRole) for item in self.country_selector.selectedItems()]

    def country_selection_changed(self):
        self.year = datetime.now().year
        combined = {}

        selected_codes = self.get_selected_country_codes()

        ref_code = self.ref_country_combo.currentData()
        if ref_code and ref_code not in selected_codes:
            selected_codes.append(ref_code)

        for code in selected_codes:
            try:
                ch = holidays.CountryHoliday(code, years=self.year)
                for date, name in ch.items():
                    if isinstance(date, tuple):
                        continue
                    combined[(date, code)] = name
            except Exception as e:
                print(f"Failed to load holidays for {code}: {e}")

        self.combined_holidays = combined
        self.highlight_holidays()
        self.highlight_db_events()
        self.hide_non_current_month_days()
        self.load_holidays_list()
        self.load_long_weekends()
        self.update_converted_times()

    def highlight_holidays(self):
        fmt_holiday = QTextCharFormat()
        fmt_holiday.setBackground(QColor("#FFDDDD"))
        fmt_holiday.setFontWeight(QFont.Weight.Bold)

        fmt_event = QTextCharFormat()
        fmt_event.setBackground(QColor("#DDFFDD"))
        fmt_event.setFontWeight(QFont.Weight.Bold)

        fmt_custom = QTextCharFormat()
        fmt_custom.setBackground(QColor("#CCCCFF"))
        fmt_custom.setFontItalic(True)

        self.calendar_widget.setDateTextFormat(QDate(), QTextCharFormat())

        for (date, _), _name in self.combined_holidays.items():
            qdate = QDate(date.year, date.month, date.day)
            self.calendar_widget.setDateTextFormat(qdate, fmt_holiday)

        for event in self.ics_events:
            date = event.begin.date()
            qdate = QDate(date.year, date.month, date.day)
            self.calendar_widget.setDateTextFormat(qdate, fmt_event)

        for date in self.custom_events:
            qdate = QDate(date.year, date.month, date.day)
            self.calendar_widget.setDateTextFormat(qdate, fmt_custom)

    def highlight_db_events(self):
        """Highlight calendar dates that have database events"""
        try:
            self.db_events_cache = self.event_model.get_all_events_by_user(self.current_user_id)
        except Exception as e:
            print(f"Error loading events for highlighting: {e}")
            self.db_events_cache = []
            self.db_connected = False
            if hasattr(self, 'status_label'):
                self.update_status_bar()
            return
    
        fmt_db_event = QTextCharFormat()
        fmt_db_event.setBackground(QColor("#E6E6FA"))
        fmt_db_event.setFontWeight(QFont.Weight.Bold)
    
        for event in self.db_events_cache:
            try:
                event_start = event['EventStart']
                if isinstance(event_start, str):
                    event_date = datetime.strptime(event_start, "%Y-%m-%d %H:%M:%S").date()
                elif isinstance(event_start, datetime):
                    event_date = event_start.date()
                else:
                    continue
            
                qdate = QDate(event_date.year, event_date.month, event_date.day)
                self.calendar_widget.setDateTextFormat(qdate, fmt_db_event)
            except Exception as e:
                print(f"Error highlighting event date: {e}")
                continue
                
        if hasattr(self, 'status_label'):
            self.update_status_bar()

    def hide_non_current_month_days(self):
        fmt_invisible = QTextCharFormat()
        fmt_invisible.setForeground(QColor(255, 255, 255, 0))

        fmt_normal = QTextCharFormat()

        current_month = self.calendar_widget.monthShown()
        current_year = self.calendar_widget.yearShown()

        first_day = QDate(current_year, current_month, 1)
        last_day = first_day.addMonths(1).addDays(15)

        date = first_day.addDays(-15)
        while date <= last_day:
            if date.month() != current_month:
                self.calendar_widget.setDateTextFormat(date, fmt_invisible)
            else:
                self.calendar_widget.setDateTextFormat(date, fmt_normal)
            date = date.addDays(1)

        self.highlight_holidays()
        self.highlight_db_events()

    def date_clicked(self, qdate):
        self.selected_date = datetime(qdate.year(), qdate.month(), qdate.day()).date()
        self.load_holiday_details()
        self.load_db_events()

    def load_holidays_list(self):
        """Load holidays into the list widget"""
        self.holidays_list.clear()
        
        if not self.combined_holidays:
            self.holidays_list.addItem("No holidays found for selected countries")
            return
            
        sorted_holidays = sorted(self.combined_holidays.items(), key=lambda x: x[0][0])
        
        for (date, code), name in sorted_holidays:
            country_name = self.get_country_name(code)
            display_text = f"{date.strftime('%Y-%m-%d')} - {country_name}: {name}"
            item = QListWidgetItem(display_text)
            item.setData(Qt.ItemDataRole.UserRole, (date, name))
            self.holidays_list.addItem(item)
        
        print(f"Loaded {len(sorted_holidays)} holidays into list")

    def holiday_item_clicked(self, item):
        date, name = item.data(Qt.ItemDataRole.UserRole)
        self.selected_date = date
        self.calendar_widget.setSelectedDate(QDate(date.year, date.month, date.day))
        self.load_holiday_details()

    def load_holiday_details(self):
        lines = []
        for (date, code), name in self.combined_holidays.items():
            if date == self.selected_date:
                lines.append(f"Holiday ({self.get_country_name(code)}): {name}")

        for event in self.ics_events:
            if event.begin.date() == self.selected_date:
                lines.append(f"ICS Event: {event.name}")

        self.details_text.setText("\n".join(lines) if lines else "No holidays or events on this date.")

    def load_long_weekends(self):
        """Load long weekend suggestions"""
        self.long_weekends_list.clear()
        
        selected_codes = self.get_selected_country_codes()
        if not selected_codes:
            self.long_weekends_list.addItem("Select countries to see long weekends")
            return
            
        year = datetime.now().year
        weekends = []

        def is_holiday(date):
            for (d, _), _name in self.combined_holidays.items():
                if d == date:
                    return True
            return False

        dt = datetime(year, 1, 1).date()
        end = datetime(year, 12, 31).date()

        while dt <= end:
            wd = dt.weekday()
            if wd == 4 or wd == 5:
                length = 0
                seq = []
                check_date = dt
                while check_date <= end:
                    if check_date.weekday() >= 5 or is_holiday(check_date):
                        length += 1
                        seq.append(check_date)
                        check_date += timedelta(days=1)
                    else:
                        break
                if length >= 3:
                    weekends.append(seq)
                    dt = seq[-1] + timedelta(days=1)
                    continue
            dt += timedelta(days=1)

        if not weekends:
            self.long_weekends_list.addItem("No long weekends found for selected countries")
        else:
            for seq in weekends:
                s = seq[0].strftime("%Y-%m-%d")
                e = seq[-1].strftime("%Y-%m-%d")
                self.long_weekends_list.addItem(f"🌴 Long weekend ({len(seq)} days): {s} to {e}")
        
        print(f"Found {len(weekends)} long weekends")

    def import_ics(self):
        from PyQt6.QtWidgets import QFileDialog
        fname, _ = QFileDialog.getOpenFileName(self, "Open ICS File", "", "ICS Files (*.ics)")
        if not fname:
            return
        try:
            with open(fname, "r", encoding="utf-8") as f:
                content = f.read()
            self.ics_calendar = Calendar(content)
            self.ics_events = list(self.ics_calendar.events)
            self.highlight_holidays()
            QMessageBox.information(self, "Success", f"Loaded {len(self.ics_events)} events from ICS.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load ICS: {e}")

    def load_db_events(self):
        """Load events from database for selected date"""
        self.custom_events_list.clear()
        
        date_str = self.selected_date.strftime("%Y-%m-%d")
        
        try:
            events = self.event_model.get_events_by_user_and_date(
                self.current_user_id, 
                date_str
            )
            
            if not events:
                self.custom_events_list.addItem("No events on this date")
                self.edit_event_button.setEnabled(False)
                self.delete_event_button.setEnabled(False)
                return
            
            for event in events:
                try:
                    if isinstance(event['EventStart'], datetime):
                        start_time = event['EventStart'].strftime("%I:%M %p")
                        end_time = event['EventEnd'].strftime("%I:%M %p")
                    else:
                        start_time = str(event['EventStart'])
                        end_time = str(event['EventEnd'])
                    
                    event_text = (
                        f"{event['Title']} | "
                        f"{start_time} - {end_time} | "
                        f"{event.get('Location', 'No location')}"
                    )
                    
                    item = QListWidgetItem(event_text)
                    item.setData(Qt.ItemDataRole.UserRole, event['EventID'])
                    self.custom_events_list.addItem(item)
                    
                except Exception as e:
                    print(f"Error formatting event: {e}")
                    item = QListWidgetItem(f"{event['Title']} - Error displaying details")
                    item.setData(Qt.ItemDataRole.UserRole, event['EventID'])
                    self.custom_events_list.addItem(item)
                    
        except Exception as e:
            print(f"Error loading DB events: {e}")
            self.custom_events_list.addItem("Error loading events from database")

    def custom_event_selection_changed(self):
        selected = self.custom_events_list.selectedItems()
        has_selection = len(selected) > 0
        self.edit_event_button.setEnabled(has_selection)
        self.delete_event_button.setEnabled(has_selection)

    def add_event(self):
        """Add event to database with proper dialog"""
        if not self.db_connected:
            reply = QMessageBox.critical(
                self,
                "Database Error",
                "Cannot add event: Database is not connected.\n\nPlease check your MySQL connection.",
                QMessageBox.StandardButton.Ok
            )
            return
        
        dialog = EventDialog(self, selected_date=self.selected_date)
        
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        
        is_valid, error_msg = dialog.validate()
        if not is_valid:
            QMessageBox.warning(self, "Validation Error", error_msg)
            return
        
        event_data = dialog.get_event_data()
        
        start_str = event_data['start'].strftime("%Y-%m-%d %H:%M:%S")
        end_str = event_data['end'].strftime("%Y-%m-%d %H:%M:%S")
        
        progress = self.show_loading("Saving event to database...")
        
        try:
            success = self.event_model.add_event(
                self.current_user_id,
                event_data['title'],
                event_data['description'],
                start_str,
                end_str,
                event_data['location']
            )
            
            progress.close()
            
            if success:
                msg = QMessageBox(self)
                msg.setIcon(QMessageBox.Icon.Information)
                msg.setWindowTitle("Success")
                msg.setText("✅ Event added successfully!")
                msg.setInformativeText(f"Event: {event_data['title']}\nDate: {event_data['start'].strftime('%Y-%m-%d %I:%M %p')}")
                msg.exec()
                
                self.load_db_events()
                self.highlight_holidays()
                self.highlight_db_events()
            else:
                QMessageBox.warning(self, "Error", "❌ Failed to add event to database.\n\nPlease try again.")
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, "Error", f"❌ Error adding event:\n\n{str(e)}")

    def edit_event(self):
        """Edit selected event"""
        if not self.db_connected:
            QMessageBox.critical(
                self,
                "Database Error",
                "Cannot edit event: Database is not connected."
            )
            return
        
        selected_items = self.custom_events_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "No Selection", "ℹ️ Please select an event to edit")
            return
        
        event_id = selected_items[0].data(Qt.ItemDataRole.UserRole)
        
        if not event_id:
            QMessageBox.warning(self, "Error", "❌ Cannot edit this event")
            return
        
        progress = self.show_loading("Loading event details...")
        
        try:
            event_data = self.event_model.get_event_by_id(event_id)
            progress.close()
            
            if not event_data:
                QMessageBox.warning(self, "Error", "❌ Event not found in database")
                return
            
            dialog = EventDialog(self, event_data=event_data)
            
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            
            is_valid, error_msg = dialog.validate()
            if not is_valid:
                QMessageBox.warning(self, "Validation Error", error_msg)
                return
            
            updated_data = dialog.get_event_data()
            
            start_str = updated_data['start'].strftime("%Y-%m-%d %H:%M:%S")
            end_str = updated_data['end'].strftime("%Y-%m-%d %H:%M:%S")
            
            progress = self.show_loading("Updating event...")
            
            success = self.event_model.update_event(
                event_id,
                updated_data['title'],
                updated_data['description'],
                start_str,
                end_str,
                updated_data['location']
            )
            
            progress.close()
            
            if success:
                QMessageBox.information(self, "Success", "✅ Event updated successfully!")
                self.load_db_events()
                self.highlight_holidays()
                self.highlight_db_events()
            else:
                QMessageBox.warning(self, "Error", "❌ Failed to update event")
        except Exception as e:
            if 'progress' in locals():
                progress.close()
            QMessageBox.critical(self, "Error", f"❌ Error updating event:\n\n{str(e)}")

    def delete_event(self):
        """Delete selected event"""
        if not self.db_connected:
            QMessageBox.critical(
                self,
                "Database Error",
                "Cannot delete event: Database is not connected."
            )
            return
        
        selected_items = self.custom_events_list.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "No Selection", "ℹ️ Please select an event to delete")
            return
        
        event_id = selected_items[0].data(Qt.ItemDataRole.UserRole)
        event_text = selected_items[0].text()
        
        if not event_id:
            QMessageBox.warning(self, "Error", "❌ Cannot delete this event")
            return
        
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle("Confirm Delete")
        msg.setText("⚠️ Are you sure you want to delete this event?")
        msg.setInformativeText(f"{event_text}\n\nThis action cannot be undone.")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)
        
        if msg.exec() != QMessageBox.StandardButton.Yes:
            return
        
        progress = self.show_loading("Deleting event...")
        
        try:
            success = self.event_model.delete_event(event_id)
            progress.close()
            
            if success:
                QMessageBox.information(self, "Success", "✅ Event deleted successfully!")
                self.load_db_events()
                self.highlight_holidays()
                self.highlight_db_events()
            else:
                QMessageBox.warning(self, "Error", "❌ Failed to delete event")
        except Exception as e:
            progress.close()
            QMessageBox.critical(self, "Error", f"❌ Error deleting event:\n\n{str(e)}")

    def get_country_name(self, code):
        try:
            country = pycountry.countries.get(alpha_2=code)
            return country.name if country else code
        except Exception:
            return code

    def update_converted_times(self):
        ref_dt = self.ref_datetime_edit.dateTime().toPyDateTime()
        ref_code = self.ref_country_combo.currentData()
        if not ref_code:
            self.converted_times_label.setText("Select a reference country.")
            return

        try:
            ref_tz = pytz.country_timezones(ref_code)[0]
        except Exception:
            ref_tz = "UTC"

        ref_dt_aware = pytz.timezone(ref_tz).localize(ref_dt)

        selected_codes = self.get_selected_country_codes()
        if ref_code not in selected_codes:
            selected_codes.append(ref_code)

        results = []
        for code in selected_codes:
            try:
                tzname = pytz.country_timezones(code)[0]
                tz = pytz.timezone(tzname)
                converted = ref_dt_aware.astimezone(tz)
                timestr = converted.strftime("%Y-%m-%d %I:%M %p")
                results.append(f"{self.get_country_name(code)}: {timestr}")
            except Exception as e:
                results.append(f"{code}: N/A")

        self.converted_times_label.setText("\n".join(results))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = CalendarApp()
    w.show()
    sys.exit(app.exec())