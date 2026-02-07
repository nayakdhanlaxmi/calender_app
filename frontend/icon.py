from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont
from PyQt6.QtCore import Qt

def create_calendar_icon():
    """Create a simple calendar icon"""
    # Create a 64x64 pixmap
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    
    # Draw calendar background (white rectangle with border)
    painter.setBrush(QColor("#FFFFFF"))
    painter.setPen(QColor("#333333"))
    painter.drawRoundedRect(8, 12, 48, 44, 4, 4)
    
    # Draw calendar header (colored top bar)
    painter.setBrush(QColor("#4A90E2"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(8, 12, 48, 12, 4, 4)
    painter.drawRect(8, 20, 48, 4)
    
    # Draw date number
    painter.setPen(QColor("#333333"))
    font = QFont("Arial", 18, QFont.Weight.Bold)
    painter.setFont(font)
    painter.drawText(8, 28, 48, 28, Qt.AlignmentFlag.AlignCenter, "15")
    
    painter.end()
    
    return QIcon(pixmap)