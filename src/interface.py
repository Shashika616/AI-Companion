import os
from PyQt6.QtWidgets import (QFrame, QHBoxLayout, QMainWindow, QLabel, 
                             QPushButton, QTextEdit, QVBoxLayout, QWidget, QMenu)
from PyQt6.QtCore import Qt, QPoint, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QPixmap, QAction

class ChatOverlay(QFrame):
    def __init__(self, parent, send_callback):
        # We set this as a standalone Tool window so it can move independently 
        # but stay on top of the character.
        super().__init__()
        self.send_callback = send_callback
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(400, 500)
        
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 245);
                border: 4px solid #cc0000;
                border-radius: 20px;
            }
        """)
        
        layout = QVBoxLayout(self)
        header = QHBoxLayout()
        title = QLabel("Cynthia's Log")
        title.setStyleSheet("color: #cc0000; font-weight: bold; border: none; background: transparent;")
        
        self.close_btn = QPushButton("✕")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.setStyleSheet("background: #cc0000; color: white; border-radius: 15px; font-weight: bold;")
        self.close_btn.clicked.connect(self.hide)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.close_btn)
        layout.addLayout(header)

        self.history_view = QTextEdit()
        self.history_view.setReadOnly(True)
        self.history_view.setStyleSheet("background: white; border: 1px solid #eee; border-radius: 10px; font-size: 13px; color: #333;")
        layout.addWidget(self.history_view)

        self.input_field = QTextEdit()
        self.input_field.setPlaceholderText("Ask Cynthia something...")
        self.input_field.setFixedHeight(60)
        self.input_field.setStyleSheet("background: #f0f0f0; border-radius: 10px; padding: 5px; color: black;")
        layout.addWidget(self.input_field)

        self.send_btn = QPushButton("Send Prompt")
        self.send_btn.setStyleSheet("background: #cc0000; color: white; border-radius: 10px; padding: 8px; font-weight: bold;")
        self.send_btn.clicked.connect(self.handle_send)
        layout.addWidget(self.send_btn)

    def handle_send(self):
        text = self.input_field.toPlainText().strip()
        if text:
            self.input_field.clear()
            self.send_callback(text)

class MateWindow(QMainWindow):
    def __init__(self, brain_callback=None):
        super().__init__()
        self.brain_callback = brain_callback
        self.old_pos = None
        
        # 1. Setup the UI
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.char_label = QLabel()
        self.setCentralWidget(self.char_label)
        self.update_appearance("gemini-3.1-flash")
        
        # 2. Create the independent Overlay
        self.chat_overlay = ChatOverlay(self, self.open_talk_logic)
        
        self.start_idle_animation()

    def open_talk_logic(self, text):
        self.set_state("thinking")
        self.update_chat_view(f"<br><b style='color:blue;'>You:</b> {text}")
        if self.brain_callback:
            self.brain_callback(text)

    def update_chat_view(self, html_text):
        self.chat_overlay.history_view.insertHtml(html_text)
        # Auto-scroll
        bar = self.chat_overlay.history_view.verticalScrollBar()
        bar.setValue(bar.maximum())

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        menu.setStyleSheet("QMenu { background-color: #333; color: white; border: 1px solid #cc0000; }")
        
        talk_action = QAction("Talk to Cynthia", self)
        # Position the chat bubble next to Cynthia when opening
        talk_action.triggered.connect(self.show_chat)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.close)
        
        menu.addAction(talk_action)
        menu.addAction(quit_action)
        menu.exec(event.globalPos())

    def show_chat(self):
        # Position bubble to the left of Cynthia
        self.chat_overlay.move(self.x() - 410, self.y() - 100)
        self.chat_overlay.show()

    def update_appearance(self, state):
        image_map = {
            'thinking': 'assets/cynthia_thinking.png',
            'gemini-3.1-flash': 'assets/cynthia_idle.png',
            'gemini-3.1-flash-lite': 'assets/cynthia_low.png',
            'exhausted': 'assets/cynthia_exhausted.png'
        }
        path = image_map.get(state, 'assets/cynthia_idle.png')
        pix = QPixmap(path)
        if not pix.isNull():
            self.char_label.setPixmap(pix.scaledToHeight(350, Qt.TransformationMode.SmoothTransformation))
            self.adjustSize()

    def set_state(self, state):
        self.update_appearance(state)

    def start_idle_animation(self):
        self.idle_anim = QPropertyAnimation(self.char_label, b"geometry")
        self.idle_anim.setDuration(2500)
        rect = self.char_label.geometry()
        self.idle_anim.setStartValue(rect)
        self.idle_anim.setEndValue(rect.adjusted(0, -5, 0, 0))
        self.idle_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.idle_anim.setLoopCount(-1)
        self.idle_anim.start()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_pos:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()
            # If bubble is open, move it with Cynthia
            if self.chat_overlay.isVisible():
                self.chat_overlay.move(self.x() - 410, self.y() - 100)

    def mouseReleaseEvent(self, event):
        self.old_pos = None

    def closeEvent(self, event):
        os._exit(0)