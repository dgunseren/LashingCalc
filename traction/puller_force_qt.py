import math
import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                           QHBoxLayout, QGridLayout, QLabel, QLineEdit, 
                           QComboBox, QCheckBox, QPushButton, QTextEdit,
                           QGroupBox, QMessageBox, QSplitter)
from PyQt6.QtCore import Qt

EQUIPMENT_TYPE = {
    "INTERCOMBI": {
        "drive_axle_max_weight": 30,        
    },
    "SPMT":{
        "drive_axle_max_weight": 12, #PENDULUM axle = 6;  for axle line = 12
    }
}

PPU_TYPE = {
    "Cometto_75KW": {"Pendulum_axle": 0, "Driven_axle": 0},
    "Cometto_135KW":{"Pendulum_axle": 0, "Driven_axle": 0},
    "Z_350_DA": {"Power": 350, "Pendulum_axle": 40, "drive_axle": 13},
    "Z_150_DE": {"Power": 147, "Pendulum_axle": 20, "drive_axle": 8},  
}

PPU_COMBINATION = {
    "Z_350_DA": {"Power": 350, "Pendulum_axle": 40, "drive_axle": 13, "PPU_Q": "1"},
    "Z_150_DE": {"Power": 147, "Pendulum_axle": 20, "drive_axle": 8, "PPU_Q": "1" },
    "Z_150_DE + Z_150_DE": {"Power": 300, "Pendulum_axle": 40, "drive_axle":16, "PPU_Q": "1+1"},
    "Z_150_DE + Z_350_DA": {"Power": 500, "Pendulum_axle": 60, "drive_axle":21, "PPU_Q": "1+1"},
    "Z_350_DA + Z_350_DA": {"Power": 700, "Pendulum_axle": 80, "drive_axle":26, "PPU_Q": "1+1"},
    "Z_150_DE + Z_350_DA": {"Power": 644, "Pendulum_axle": 80, "drive_axle":29, "PPU_Q": "2+1"},
    "Z_150_DE + Z_350_DA": {"Power": 847, "Pendulum_axle": 100, "drive_axle":34, "PPU_Q": "1+2"},
    
    
}

FACTORS = {
    "Dry Asphalt/Concrete": {
        "Dynamic Friction": 0.8,
        "Rolling Resistance": 0.008,
        "Static Friction": 0.05,
    },
    "Wet Asphalt": {
        "Dynamic Friction": 0.55,
        "Rolling Resistance": 0.01,
        "Static Friction": 0.05,
    },
    "Dry unpaved road": {
        "Dynamic Friction": 0.68,
        "Rolling Resistance": 0.04,
        "Static Friction": 0.05,
    },
    "Wet unpaved road": {
        "Dynamic Friction": 0.55,
        "Rolling Resistance": 0.06,
        "Static Friction": 0.05,
    },
    "Gravel": {
        "Dynamic Friction": 0.60,
        "Rolling Resistance": 0.02,
        "Static Friction": 0.05,
    },
    "Sand": {
        "Dynamic Friction": 0.60,
        "Rolling Resistance": 0.25,
        "Static Friction": 0.05,
    }
}

def calculate_forces(Total_Weight, rolling_friction, static_friction, friction_factor,
                     slope_percent=None, slope_rise=None, slope_run=None, drive_axle_max_weight=None, number_of_axles=1):
    # If no slope is provided, assume zero slope.
    if slope_percent is None and slope_rise is None and slope_run is None:
        slope_percent = 0

    angle = 0 
    calc_slope = 0
    if slope_rise is not None and slope_run is not None:
        if slope_run == 0:
            raise ValueError("Slope run cannot be zero.")
        angle = math.atan(slope_rise / slope_run)
        calc_slope = slope_rise / slope_run
    elif slope_percent is not None:
        angle = math.atan(slope_percent / 100)
        calc_slope = slope_percent / 100
    else:
        raise ValueError("Incomplete slope input.")

    resistance = lambda x: x + rolling_friction
    static_resistance = lambda x: x + static_friction

    drive_no_slope = Total_Weight * resistance(0)
    drive_slope = Total_Weight * resistance(calc_slope)
    start_no_slope = Total_Weight * static_resistance(0)
    start_slope = Total_Weight * static_resistance(calc_slope)
    precise_drive_slope = Total_Weight * (math.sin(angle) + rolling_friction)
    precise_start_slope = Total_Weight * (math.sin(angle) + static_friction)
    
    axle_load = Total_Weight / number_of_axles


###########################FUNCTIONS########################################
    
    def drive_axle_no_required(required_force, axle_load, drive_axle_max_weight, friction_factor):
        
        drive_axles = 0
        
        while drive_axles < 30:
            catalog_permissible_traction = drive_axles * drive_axle_max_weight
            calc_traction = drive_axles * axle_load * friction_factor
            Tractive_Force_calculated  = min(catalog_permissible_traction, calc_traction)
            
            if Tractive_Force_calculated > required_force:
                return drive_axles, Tractive_Force_calculated
            drive_axles += 1
        return drive_axles, Tractive_Force_calculated
    
            
    def ppu_needed(drive_axles, number_of_axles):
        
        closest_ppu = None
        min_distance = float('inf')
        
        for key, values in PPU_COMBINATION.items():
            
            pp_pendulum = values.get ('Pendulum_axle')
            pp_drive = values.get ('drive_axle')
            ppu_q = values.get ('PPU_Q')
            
            if pp_pendulum >= number_of_axles and pp_drive >= drive_axles:
                
                distance = math.sqrt ((pp_pendulum - number_of_axles)**2 + (pp_drive - drive_axles)**2)
                
                if distance < min_distance:
                    min_distance = distance
                    closest_ppu = (key, values)
                    
                    print(closest_ppu)
                    
        return closest_ppu

    def trucks_needed(required_force):
        number_of_trucks = 1
        while number_of_trucks < 30:
            Tractive_Force = (drive_axle_max_weight * number_of_trucks) * friction_factor
            if Tractive_Force > required_force:
                return number_of_trucks, Tractive_Force
            number_of_trucks += 1
        return number_of_trucks, Tractive_Force



#########################CALCULATIONS###############################################

    Number_of_drive_axles_DNS, SPMT_TF_DNS = drive_axle_no_required(drive_no_slope, axle_load, drive_axle_max_weight, friction_factor)
    Number_of_drive_axles_DS, SPMT_TF_DS = drive_axle_no_required(drive_slope, axle_load, drive_axle_max_weight, friction_factor)
    Number_of_drive_axles_SNS, SPMT_TF_SNS = drive_axle_no_required(start_no_slope, axle_load, drive_axle_max_weight, friction_factor)
    Number_of_drive_axles_SS, SPMT_TF_SS = drive_axle_no_required(start_slope, axle_load, drive_axle_max_weight, friction_factor)
    Number_of_drive_axles_PD, SPMT_TF_PD = drive_axle_no_required(precise_drive_slope, axle_load, drive_axle_max_weight, friction_factor)
    Number_of_drive_axles_PS, SPMT_TF_PS = drive_axle_no_required(precise_start_slope, axle_load, drive_axle_max_weight, friction_factor)
    
    ppu_DNS = ppu_needed(Number_of_drive_axles_DNS, number_of_axles)
    ppu_DS = ppu_needed(Number_of_drive_axles_DS, number_of_axles)
    ppu_SNS = ppu_needed(Number_of_drive_axles_SNS, number_of_axles)
    ppu_SS = ppu_needed(Number_of_drive_axles_SS, number_of_axles)
    ppu_PD = ppu_needed(Number_of_drive_axles_PD, number_of_axles)
    ppu_PS = ppu_needed(Number_of_drive_axles_PS, number_of_axles)
    
    truck_number_needed_DNS, Tractive_Force_DNS = trucks_needed(drive_no_slope)
    truck_number_needed_DS, Tractive_Force_DS = trucks_needed(drive_slope)
    truck_number_needed_SNS, Tractive_Force_SNS = trucks_needed(start_no_slope)
    truck_number_needed_SS, Tractive_Force_SS = trucks_needed(start_slope)
    truck_number_needed_PD, Tractive_Force_PD = trucks_needed(precise_drive_slope)
    truck_number_needed_PS, Tractive_Force_PS = trucks_needed(precise_start_slope)


##################################LISTS###############################################

    Required_Pulling_Forces = [
        drive_no_slope, 
        drive_slope, 
        start_no_slope, 
        start_slope
    ]
    
    Precise_Slopes = [
        precise_drive_slope, 
        precise_start_slope
    ]
    
    SPMT_PPU = [
        ppu_DNS, 
        ppu_DS, 
        ppu_SNS, 
        ppu_SS, 
        ppu_PD, 
        ppu_PS
    ]
    
    SPMT_drive_axles = [
        Number_of_drive_axles_DNS, 
        Number_of_drive_axles_DS, 
        Number_of_drive_axles_SNS, 
        Number_of_drive_axles_SS, 
        Number_of_drive_axles_PD, 
        Number_of_drive_axles_PS
    ]
    
    SPMT_Tractive_Forces = [
        SPMT_TF_DNS, 
        SPMT_TF_DS, 
        SPMT_TF_SNS, 
        SPMT_TF_SS, 
        SPMT_TF_PD, 
        SPMT_TF_PS
    ]

    Tractive_Forces = [
        Tractive_Force_DNS, 
        Tractive_Force_DS, 
        Tractive_Force_SNS, 
        Tractive_Force_SS, 
        Tractive_Force_PD, 
        Tractive_Force_PS
    ]
    
    
    Truck_Numbers = [
        truck_number_needed_DNS, 
        truck_number_needed_DS, 
        truck_number_needed_SNS, 
        truck_number_needed_SS, 
        truck_number_needed_PD,
        truck_number_needed_PS
    ]

############################################################################

    return Tractive_Forces, Truck_Numbers, Required_Pulling_Forces, Precise_Slopes, angle, calc_slope, SPMT_Tractive_Forces, SPMT_PPU, SPMT_drive_axles

class PullerForceCalculator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Puller Force Calculator")
        self.setup_ui()
        
    def setup_ui(self):
        # Main widget and splitter
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        
        # Create splitter for left and right panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel (calculator)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        # Input fields group
        input_group = QGroupBox("Input Parameters")
        input_layout = QGridLayout()
        
        # Define input fields
        self.input_fields = [
            {
                "type": "combobox",
                "label": "Equipment Type:",
                "var_name": "equipment_type",
                "values": list(EQUIPMENT_TYPE.keys()),
                "callback": self.on_equipment_change,
                "row": 0
            },
            {
                "type": "entry",
                "label": "Number of axles:",
                "var_name": "axles_entry",
                "initially_hidden": True,
                "label_var_name": "axles_label",
                "row": 1
            },
            {
                "type": "entry",
                "label": "Total weight (in tonnes):",
                "var_name": "weight_entry",
                "row": 2
            },
            {
                "type": "combobox",
                "label": "Surface type:",
                "var_name": "surface_type",
                "values": list(FACTORS.keys()),
                "row": 3
            },
            {
                "type": "checkbox",
                "label": "Is there a slope?",
                "var_name": "slope_check",
                "callback": self.toggle_slope,
                "row": 4
            }
        ]
        
        # Create input fields from definitions
        for field in self.input_fields:
            # Create label if needed
            if "label" in field:
                label = QLabel(field["label"])
                input_layout.addWidget(label, field["row"], 0)
                if "label_var_name" in field:
                    setattr(self, field["label_var_name"], label)
            
            # Create input widget based on type
            if field["type"] == "combobox":
                widget = QComboBox()
                widget.addItems(field["values"])
                if "callback" in field:
                    widget.currentTextChanged.connect(field["callback"])
            elif field["type"] == "entry":
                widget = QLineEdit()
            elif field["type"] == "checkbox":
                widget = QCheckBox()
                if "callback" in field:
                    widget.stateChanged.connect(field["callback"])
            
            # Store widget reference and add to layout
            setattr(self, field["var_name"], widget)
            input_layout.addWidget(widget, field["row"], 1)
            
            # Handle initially hidden fields
            if field.get("initially_hidden", False):
                widget.hide()
                if "label_var_name" in field:
                    getattr(self, field["label_var_name"]).hide()
        
        input_group.setLayout(input_layout)
        left_layout.addWidget(input_group)
        
        # Slope input group
        self.slope_group = QGroupBox("Slope Parameters")
        slope_layout = QVBoxLayout()
        
        # Percent input
        percent_layout = QHBoxLayout()
        self.slope_percent_label = QLabel("Slope percentage:")
        self.slope_percent_entry = QLineEdit()
        percent_layout.addWidget(self.slope_percent_label)
        percent_layout.addWidget(self.slope_percent_entry)
        slope_layout.addLayout(percent_layout)
        
        # Rise/Run checkbox
        self.use_ratio = QCheckBox("Use rise and run")
        self.use_ratio.stateChanged.connect(self.toggle_slope_inputs)
        slope_layout.addWidget(self.use_ratio)
        
        # Rise/Run inputs
        rise_run_layout = QGridLayout()
        self.slope_rise_label = QLabel("Slope rise:")
        self.slope_rise_entry = QLineEdit()
        self.slope_run_label = QLabel("Slope run:")
        self.slope_run_entry = QLineEdit()
        rise_run_layout.addWidget(self.slope_rise_label, 0, 0)
        rise_run_layout.addWidget(self.slope_rise_entry, 0, 1)
        rise_run_layout.addWidget(self.slope_run_label, 1, 0)
        rise_run_layout.addWidget(self.slope_run_entry, 1, 1)
        slope_layout.addLayout(rise_run_layout)
        
        self.slope_group.setLayout(slope_layout)
        self.slope_group.hide()
        left_layout.addWidget(self.slope_group)
        
        # Calculate button
        calculate_button = QPushButton("Calculate")
        calculate_button.clicked.connect(self.calculate)
        left_layout.addWidget(calculate_button)
        
        # Output area
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        font = self.output_text.font()
        font.setFamily("Courier New")  # Use monospace font
        font.setPointSize(10)
        self.output_text.setFont(font)
        left_layout.addWidget(self.output_text)
        
        # Right panel (info)
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Info checkboxes in a horizontal layout
        checkbox_layout = QHBoxLayout()
        self.show_friction = QCheckBox("Show Friction Factors")
        self.show_friction.stateChanged.connect(self.toggle_friction_info)
        checkbox_layout.addWidget(self.show_friction)
        
        self.show_formulas_checkbox = QCheckBox("Show Calculation Formulas")
        self.show_formulas_checkbox.stateChanged.connect(self.toggle_formulas_info)
        checkbox_layout.addWidget(self.show_formulas_checkbox)
        right_layout.addLayout(checkbox_layout)
        
        # Friction info frame
        self.friction_group = QGroupBox("Friction Factors Information")
        self.friction_text = QTextEdit()
        self.friction_text.setReadOnly(True)
        friction_layout = QVBoxLayout()
        friction_layout.addWidget(self.friction_text)
        self.friction_group.setLayout(friction_layout)
        self.friction_group.hide()
        right_layout.addWidget(self.friction_group)
        
        # Formulas info frame
        self.formulas_group = QGroupBox("Calculation Formulas")
        self.formulas_text = QTextEdit()
        self.formulas_text.setReadOnly(True)
        formulas_layout = QVBoxLayout()
        formulas_layout.addWidget(self.formulas_text)
        self.formulas_group.setLayout(formulas_layout)
        self.formulas_group.hide()
        right_layout.addWidget(self.formulas_group)
        
        # Add panels to splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 2)  # Left panel gets 2/3 of space
        splitter.setStretchFactor(1, 1)  # Right panel gets 1/3 of space
        
        main_layout.addWidget(splitter)
        
    def on_equipment_change(self, text):
        if text == "SPMT":
            self.axles_label.show()
            self.axles_entry.show()
        else:
            self.axles_label.hide()
            self.axles_entry.hide()
            self.axles_entry.clear()  # Clear the entry when hidden
        
    def toggle_slope(self, state):
        self.slope_group.setVisible(state == Qt.CheckState.Checked.value)
        
    def toggle_slope_inputs(self, state):
        use_ratio = state == Qt.CheckState.Checked.value
        self.slope_percent_label.setVisible(not use_ratio)
        self.slope_percent_entry.setVisible(not use_ratio)
        self.slope_rise_label.setVisible(use_ratio)
        self.slope_rise_entry.setVisible(use_ratio)
        self.slope_run_label.setVisible(use_ratio)
        self.slope_run_entry.setVisible(use_ratio)
            
    def calculate(self):
        try:
            # Get input values
            Total_Weight = float(self.weight_entry.text())
            equipment_type = self.equipment_type.currentText()
            
            # Get number of axles only for SPMT
            if equipment_type == "SPMT":
                try:
                    number_of_axles = float(self.axles_entry.text())
                    if number_of_axles <= 0:
                        QMessageBox.critical(self, "Input Error", "Number of axles must be greater than 0.")
                        return
                except ValueError:
                    QMessageBox.critical(self, "Input Error", "Invalid input for number of axles.")
                    return
            else:
                number_of_axles = 1  # Default value for non-SPMT equipment

            surface_type = self.surface_type.currentText()

            # Get drive axle weight based on equipment type
            drive_axle_max_weight = EQUIPMENT_TYPE[equipment_type]["drive_axle_max_weight"]
            
            # Get surface factors
            factors = FACTORS.get(surface_type, {})
            friction_factor = factors["Dynamic Friction"]
            rolling_friction = factors["Rolling Resistance"]
            static_friction = factors["Static Friction"]

            # Handle slope inputs
            slope_percent = None
            slope_rise = None
            slope_run = None

            if self.slope_check.isChecked():
                if self.use_ratio.isChecked():
                    try:
                        slope_rise = float(self.slope_rise_entry.text())
                        slope_run = float(self.slope_run_entry.text())
                        if slope_run == 0:
                            QMessageBox.critical(self, "Input Error", "Slope Run cannot be zero.")
                            return
                    except ValueError:
                        QMessageBox.critical(self, "Input Error", "Invalid input for slope rise/run.")
                        return
                else:
                    try:
                        slope_percent = float(self.slope_percent_entry.text())
                    except ValueError:
                        QMessageBox.critical(self, "Input Error", "Invalid input for slope percentage.")
                        return

            # Calculate forces
            try:
                (Tractive_Forces, Truck_Numbers, Required_Pulling_Forces,
                 Precise_Slopes, angle, calc_slope, SPMT_Tractive_Forces, SPMT_PPU, SPMT_drive_axles) = calculate_forces(
                    Total_Weight, rolling_friction, static_friction, friction_factor,
                    slope_percent, slope_rise, slope_run, drive_axle_max_weight, number_of_axles
                )
            except Exception as e:
                QMessageBox.critical(self, "Calculation Error", str(e))
                return

            # Format and display results
            if equipment_type == "SPMT":
                result = []
                # Header
                result.append("Condition                          Pulling Force  Tractive Force  Drive Axles        PPU           Number of PPU")
                result.append("                                         (t)           (t)")
                result.append("=" * 124)
                
                # Format string for data rows
                fmt = "{:<35} {:>13.2f} {:>14.2f} {:>11d} {:>10} {:>10}"
                
                # Data rows
                result.append(fmt.format(
                    "Drive, No Slope",
                    Required_Pulling_Forces[0], 
                    SPMT_Tractive_Forces[0],
                    SPMT_drive_axles[0],
                    SPMT_PPU[0][0],
                    SPMT_PPU[0][1].get('PPU_Q')
                ))
                result.append(fmt.format(
                    "Drive, With Slope (approx)",
                    Required_Pulling_Forces[1], 
                    SPMT_Tractive_Forces[1],
                    SPMT_drive_axles[1],
                    SPMT_PPU[1][0],
                    SPMT_PPU[1][1].get('PPU_Q')
                ))
                result.append(fmt.format(
                    "Precise Drive Slope",
                    Precise_Slopes[0], 
                    SPMT_Tractive_Forces[4],
                    SPMT_drive_axles[4],
                    SPMT_PPU[4][0],
                    SPMT_PPU[4][1].get('PPU_Q')
                ))
                result.append(fmt.format(
                    "Start, No Slope",
                    Required_Pulling_Forces[2], 
                    SPMT_Tractive_Forces[2],
                    SPMT_drive_axles[2],
                    SPMT_PPU[2][0],
                    SPMT_PPU[2][1].get('PPU_Q')
                ))
                result.append(fmt.format(
                    "Start, With Slope (approx)",
                    Required_Pulling_Forces[3], 
                    SPMT_Tractive_Forces[3],
                    SPMT_drive_axles[3],
                    SPMT_PPU[3][0],
                    SPMT_PPU[3][1].get('PPU_Q')
                ))
                result.append(fmt.format(
                    "Precise Start Slope",
                    Precise_Slopes[1], 
                    SPMT_Tractive_Forces[5],
                    SPMT_drive_axles[5],
                    SPMT_PPU[5][0],
                    SPMT_PPU[5][1].get('PPU_Q')
                ))
            else:
                result = []
                # Header
                result.append("Condition                          Pulling Force  Tractive Force  Trucks")
                result.append("                                         (t)           (t)")
                result.append("=" * 100)
                
                # Format string for data rows
                fmt = "{:<35} {:>13.2f} {:>14.2f} {:>7d}"
                
                # Data rows
                result.append(fmt.format(
                    "Drive, No Slope",
                    Required_Pulling_Forces[0], 
                    Tractive_Forces[0],
                    Truck_Numbers[0]
                ))
                result.append(fmt.format(
                    "Drive, With Slope (approx)",
                    Required_Pulling_Forces[1], 
                    Tractive_Forces[1],
                    Truck_Numbers[1]
                ))
                result.append(fmt.format(
                    "Precise Drive Slope",
                    Precise_Slopes[0], 
                    Tractive_Forces[4],
                    Truck_Numbers[4]
                ))
                result.append(fmt.format(
                    "Start, No Slope",
                    Required_Pulling_Forces[2], 
                    Tractive_Forces[2],
                    Truck_Numbers[2]
                ))
                result.append(fmt.format(
                    "Start, With Slope (approx)",
                    Required_Pulling_Forces[3], 
                    Tractive_Forces[3],
                    Truck_Numbers[3]
                ))
                result.append(fmt.format(
                    "Precise Start Slope",
                    Precise_Slopes[1], 
                    Tractive_Forces[5],
                    Truck_Numbers[5]
                ))

            # Add slope information
            result.extend([
                "",
                f"Slope angle:      {math.degrees(angle):>8.2f}°",
                f"Slope percentage: {calc_slope * 100:>8.2f}%"
            ])

            self.output_text.setPlainText("\n".join(result))

        except ValueError as e:
            QMessageBox.critical(self, "Input Error", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An unexpected error occurred: {str(e)}")

    def toggle_friction_info(self, state):
        if state == Qt.CheckState.Checked.value:
            self.friction_group.show()
            self.show_friction_info()
        else:
            self.friction_group.hide()
            
    def toggle_formulas_info(self, state):
        if state == Qt.CheckState.Checked.value:
            self.formulas_group.show()
            self.show_formulas()
        else:
            self.formulas_group.hide()
            
    def show_friction_info(self):
        # Define column widths
        col1_width = 20  # Surface name
        col2_width = 10  # DF
        col3_width = 10  # RR
        col4_width = 10  # SF
        
        # Create header
        header = f"{'Surface':<{col1_width}} | {'DF':<{col2_width}} | {'RR':<{col3_width}} | {'SF':<{col4_width}}"
        separator = "-" * (col1_width + col2_width + col3_width + col4_width + 9)  # 9 for separators and spaces
        
        # Create table rows
        info_lines = ["Surface Factors Table", "", header, separator]
        
        for surface, factors in FACTORS.items():
            df = factors["Dynamic Friction"]
            rr = factors["Rolling Resistance"]
            sf = factors["Static Friction"]
            
            # Format each row with proper alignment
            row = f"{surface:<{col1_width}} | {df:<{col2_width}.3f} | {rr:<{col3_width}.3f} | {sf:<{col4_width}.3f}"
            info_lines.append(row)
        
        # Add legend
        info_lines.extend([
            "",
            "DF = Dynamic Friction Factor",
            "RR = Rolling Resistance Factor",
            "SF = Static Friction Factor"
        ])
        
        self.friction_text.setPlainText("\n".join(info_lines))
        
    def show_formulas(self):
        formulas = [
            "Calculation Formulas Used:",
            "",
            "Legend:",
            "W - Weight (in tonnes)",
            "S_F - Static Friction",
            "R_R - Rolling Resistance",
            "RRF - Rolling Resistance Factor",
            "SFF - Static Friction Factor",
            "DAW - Drive Axle Weight = 30 tonnes",
            "",
            "1. Basic Forces:",
            "   • Rolling Resistance = W × RRF",
            "   • Static Resistance = W × SFF",
            "",
            "2. Slope Forces:",
            "   • Slope Angle (θ) = arctan(rise/run) \n or Slope Angle (θ) =arctan(slope_percent/100)",
            "   • Drive Force on Slope = W × sin(θ)",
            "   • Start Force on Slope = W × (sin(θ) + S_F)",
            "",
            "3. Required Forces:",
            "   • Drive, No Slope = W × R_R",
            "   • Drive, With Slope = W × (R_R + slope)",
            "   • Start, No Slope = W × S_F",
            "   • Start, With Slope = W × (S_F + slope)",
            "",
            "4. Tractive Force:",
            "   • Tractive Force = DAW × Friction Factor",
            "   • Number of Trucks =\n = rounded up of (Required Force / Tractive Force)"
        ]
        
        self.formulas_text.setPlainText("\n".join(formulas))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PullerForceCalculator()
    window.show()
    sys.exit(app.exec()) 