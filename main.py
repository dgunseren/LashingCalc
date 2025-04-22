from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QLabel, QApplication)
from PyQt6.QtCore import Qt
import sys
from traction.puller_force_qt01 import PullerForceCalculator
from traction.ground_pressure_qt import GroundPressureCalculator
from ui import MainWindow as LashingMainWindow

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lashing App")
        self.setup_ui()

    def setup_ui(self):
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title label
        title_label = QLabel("Lashing App")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin: 20px;")
        layout.addWidget(title_label)

        # Buttons layout
        buttons_layout = QVBoxLayout()
        buttons_layout.setSpacing(20)

        # Lashing Calculator button
        lashing_button = QPushButton("Lashing Calculator")
        lashing_button.setMinimumHeight(50)
        lashing_button.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)
        lashing_button.clicked.connect(self.open_lashing_calculator)
        buttons_layout.addWidget(lashing_button)

        # Puller Force Calculator button
        puller_button = QPushButton("Puller Force Calculator")
        puller_button.setMinimumHeight(50)
        puller_button.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        puller_button.clicked.connect(self.open_puller_calculator)
        buttons_layout.addWidget(puller_button)

        # Ground Pressure Calculator button
        ground_button = QPushButton("Ground Pressure Calculator")
        ground_button.setMinimumHeight(50)
        ground_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #0b7dda;
            }
        """)
        ground_button.clicked.connect(self.open_ground_calculator)
        buttons_layout.addWidget(ground_button)

        layout.addLayout(buttons_layout)

    def open_lashing_calculator(self):
        self.lashing_window = LashingMainWindow()
        self.lashing_window.show()

    def open_puller_calculator(self):
        self.puller_window = PullerForceCalculator()
        self.puller_window.show()

    def open_ground_calculator(self):
        self.ground_window = GroundPressureCalculator()
        self.ground_window.show()

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()















