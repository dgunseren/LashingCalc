from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QLabel, QComboBox, QLineEdit, QPushButton, 
                            QMessageBox, QTextEdit, QCheckBox, QGroupBox)
from PyQt6.QtCore import Qt
import math

class GroundPressureCalculator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Ground Pressure Calculator")
        self.setup_ui()

    def setup_ui(self):
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)

        # Input group
        input_group = QGroupBox("Inputs")
        input_layout = QVBoxLayout()

        # Manufacturer dropdown
        manufacturer_layout = QHBoxLayout()
        manufacturer_label = QLabel("Manufacturer:")
        self.manufacturer_combo = QComboBox()
        self.manufacturer_combo.addItems(["Scheuerle", "Goldhofer"])
        self.manufacturer_combo.currentTextChanged.connect(self.update_transporter_options)
        manufacturer_layout.addWidget(manufacturer_label)
        manufacturer_layout.addWidget(self.manufacturer_combo)
        input_layout.addLayout(manufacturer_layout)

        # Transporter type dropdown
        transporter_layout = QHBoxLayout()
        transporter_label = QLabel("Type of Transporter:")
        self.transporter_combo = QComboBox()
        transporter_layout.addWidget(transporter_label)
        transporter_layout.addWidget(self.transporter_combo)
        input_layout.addLayout(transporter_layout)

        # Number of axles dropdown
        axles_layout = QHBoxLayout()
        axles_label = QLabel("Number of Axles:")
        self.axles_combo = QComboBox()
        self.axles_combo.addItems([str(i) for i in range(1, 101)])
        axles_layout.addWidget(axles_label)
        axles_layout.addWidget(self.axles_combo)
        input_layout.addLayout(axles_layout)

        # Number of files dropdown
        files_layout = QHBoxLayout()
        files_label = QLabel("Number of Files:")
        self.files_combo = QComboBox()
        self.files_combo.addItems(["2", "3", "4"])
        self.files_combo.currentTextChanged.connect(self.update_transporter_options)
        files_layout.addWidget(files_label)
        files_layout.addWidget(self.files_combo)
        input_layout.addLayout(files_layout)

        # Weight entry
        weight_layout = QHBoxLayout()
        weight_label = QLabel("Weight of Cargo (tonnes):")
        self.weight_entry = QLineEdit()
        weight_layout.addWidget(weight_label)
        weight_layout.addWidget(self.weight_entry)
        input_layout.addLayout(weight_layout)

        # Combination type entry
        combination_layout = QHBoxLayout()
        combination_label = QLabel("Combination Type:")
        self.combination_entry = QLineEdit()
        self.combination_entry.setPlaceholderText("no1-no2-no3-...")
        combination_layout.addWidget(combination_label)
        combination_layout.addWidget(self.combination_entry)
        input_layout.addLayout(combination_layout)

        # Spacer checkbox and dropdown
        spacer_layout = QHBoxLayout()
        self.spacer_check = QCheckBox("Spacer")
        self.spacer_check.stateChanged.connect(self.toggle_spacer_dropdown)
        spacer_layout.addWidget(self.spacer_check)
        input_layout.addLayout(spacer_layout)

        # Spacer axle dropdown (initially hidden)
        spacer_axle_layout = QHBoxLayout()
        spacer_axle_label = QLabel("Spacer Axle:")
        self.spacer_axle_combo = QComboBox()
        self.spacer_axle_combo.addItems([str(i) for i in range(2, 10, 2)])
        spacer_axle_layout.addWidget(spacer_axle_label)
        spacer_axle_layout.addWidget(self.spacer_axle_combo)
        self.spacer_axle_label = spacer_axle_label
        self.spacer_axle_combo.setVisible(False)
        spacer_axle_label.setVisible(False)
        input_layout.addLayout(spacer_axle_layout)

        # Calculate button
        self.calculate_button = QPushButton("Calculate")
        self.calculate_button.clicked.connect(self.calculate_ground_pressure)
        input_layout.addWidget(self.calculate_button)

        input_group.setLayout(input_layout)
        layout.addWidget(input_group)

        # Output group
        output_group = QGroupBox("Results")
        output_layout = QVBoxLayout()
        self.result_text = QTextEdit()
        self.result_text.setReadOnly(True)
        output_layout.addWidget(self.result_text)
        output_group.setLayout(output_layout)
        layout.addWidget(output_group)

        # Initialize transporter options
        self.update_transporter_options()

    def update_transporter_options(self):
        manufacturer = self.manufacturer_combo.currentText()
        if manufacturer == "Scheuerle":
            self.transporter_combo.clear()
            self.transporter_combo.addItems(["INTERCOMBI", "FLATCOMBI", "EUROCOMBI", "SPMT"])
        elif manufacturer == "Goldhofer":
            self.transporter_combo.clear()
            self.transporter_combo.addItems(["FT SERIES", "THP/SL-S SERIES", "THP/SL-L SERIES", "THP/SL SERIES", "SPMT"])
        else:
            self.transporter_combo.clear()

    def toggle_spacer_dropdown(self, state):
        self.spacer_axle_label.setVisible(state == Qt.CheckState.Checked.value)
        self.spacer_axle_combo.setVisible(state == Qt.CheckState.Checked.value)

    def calculate_ground_pressure(self):
        try:
            manufacturer = self.manufacturer_combo.currentText()
            transporter = self.transporter_combo.currentText()
            axles = int(self.axles_combo.currentText())
            files = int(self.files_combo.currentText())
            weight_of_cargo = float(self.weight_entry.text())
            combination_input = self.combination_entry.text()
            spacer = self.spacer_check.isChecked()
            spacer_axle = int(self.spacer_axle_combo.currentText()) if spacer else 0

            # Validate combination input
            try:
                combination = list(map(int, combination_input.split('-')))
            except ValueError:
                QMessageBox.critical(self, "Error", "Invalid combination type format! Please use numbers separated by dashes (e.g., 2-3-4).")
                return

            # SCHEUERLE nested dictionary
            SCHEUERLE = {
                "INTERCOMBI": {
                    "axle_space": 1500,  # in mm
                    "transporter_weight_perAxle": 3.3,  # in tonnes
                    "file_width": {2: 3000, 3: 5000, 4: 6300},  # in mm
                    "connector_weight_perFile": {3: 0.06, 4: 0.06},  # in tonnes
                    "spacer_weight_perAxle": 2  # in tonnes
                },
                "FLATCOMBI": {
                    "axle_space": 1500,
                    "transporter_weight_perAxle": 3.3,
                    "file_width": {2: 3000, 3: 5000, 4: 6300},
                    "connector_weight_perFile": {3: 0.06, 4: 0.06},
                    "spacer_weight_perAxle": 0.06
                },
                "EUROCOMBI": {
                    "axle_space": 1500,
                    "transporter_weight_perAxle": 3.3,
                    "file_width": {2: 2750, 4: 5800},
                    "connector_weight_perFile": {3: 0.06, 4: 0.06},
                    "spacer_weight_perAxle": 0.06
                },
                "SPMT": {
                    "axle_space": 1400,
                    "transporter_weight": {4: 16.1, 6: 23.65},
                    "file_width": {2: 2430, 4: 5330},
                    "connector_weight_perFile": 0.16,
                    "spacer_weight": {6: 10.3},
                    "PPU": {"Z150": 4, "Z350": 7.2}
                }
            }

            scheuerle_trailers = {
                "INTERCOMBI": SCHEUERLE["EUROCOMBI"],
                "FLATCOMBI": SCHEUERLE["FLATCOMBI"],
                "EUROCOMBI": SCHEUERLE["EUROCOMBI"]
            }

            # Calculations - Scheuerle
            for key, value in scheuerle_trailers.items():
                if manufacturer == "Scheuerle" and transporter == key:
                    axle_space = value["axle_space"]
                    transporter_weight_perAxle = value["transporter_weight_perAxle"]
                    try:
                        file_width = value["file_width"][files]
                    except KeyError:
                        QMessageBox.critical(self, "Error", "NO equipment in inventory which satisfies requirements!")
                        return
                    connector_weight_perFile = value["connector_weight_perFile"][files]
                    spacer_weight_perAxle = value["spacer_weight_perAxle"]
                    break

            if manufacturer == "Scheuerle" and transporter == "SPMT":
                from collections import Counter
                trailer_counts = Counter(combination)
                transporter_weight = sum(SCHEUERLE["SPMT"]["transporter_weight"][axle_count] * count for axle_count, count in trailer_counts.items())
                if files == 4:
                    transporter_weight = 2 * transporter_weight
            else:
                transporter_weight = axles * transporter_weight_perAxle

            connector_weight = sum((value - 1) * connector_weight_perFile for value in combination)
            spacer_weight = spacer_axle * spacer_weight_perAxle if spacer else 0
            pressure_area = (axles - 1) * axle_space * file_width
            pressure_area_m2 = pressure_area * 1e-6

            total_weight = weight_of_cargo + round(transporter_weight, 2) + spacer_weight
            ground_pressure = total_weight / pressure_area_m2

            result_message = (f"Manufacturer: {manufacturer}\n"
                            f"Transporter: {transporter}\n"
                            f"Combination: {combination_input}\n"
                            f"Transporter Weight: {transporter_weight} tonnes\n"
                            f"Connector Weight: {connector_weight} tonnes\n"
                            f"Spacer Weight: {spacer_weight} tonnes\n"
                            f"Axles: {axles}\n"
                            f"Files: {files}\n"
                            f"Weight of Cargo: {weight_of_cargo} tonnes\n"
                            f"Total Weight: {total_weight} tonnes\n"
                            f"Ground Pressure: {round(ground_pressure, 2)} tonnes per square meter")

            self.result_text.setPlainText(result_message)

        except ValueError as e:
            QMessageBox.critical(self, "Error", f"Invalid input values: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An unexpected error occurred: {str(e)}")

if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    window = GroundPressureCalculator()
    window.show()
    sys.exit(app.exec()) 