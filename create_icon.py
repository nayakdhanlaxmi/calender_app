from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import Qt

def create_calendar_icon():
    """Create a simple calendar icon and save as .ico"""
    # Create a 256x256 pixmap for high quality
    pixmap = QPixmap(256, 256)
    pixmap.fill(Qt.GlobalColor.transparent)
    
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    # Draw calendar background (white rectangle with border)
    painter.setBrush(QColor("#FFFFFF"))
    painter.setPen(QColor("#333333"))
    painter.drawRoundedRect(32, 48, 192, 176, 16, 16)
    
    # Draw calendar header (colored top bar)
    painter.setBrush(QColor("#4A90E2"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(32, 48, 192, 48, 16, 16)
    painter.drawRect(32, 80, 192, 16)
    
    # Draw date number
    painter.setPen(QColor("#333333"))
    font = QFont("Arial", 72, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(32, 112, 192, 112, Qt.AlignmentFlag.AlignCenter, "15")
    
    painter.end()
    
    # Save as .ico (Windows icon format)
    pixmap.save("calendar_icon.ico")
    print("✅ Icon created: calendar_icon.ico")

if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    create_calendar_icon()
    sys.exit(0)