import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                           QPushButton, QLabel, QLineEdit, QComboBox, QHBoxLayout,
                           QGroupBox, QScrollArea, QFrame, QMenuBar, QMenu, QStackedWidget,
                           QMessageBox, QTextEdit, QRadioButton, QCheckBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QDoubleValidator, QIntValidator, QPixmap, QAction
import numpy as np
import lashing as ls
import load as ld
import forces as ff
import calcs
import latex_report
import sphericalCoords  # Add import for spherical coordinates
import random
import lashlist as ll
from PyQt6.QtCore import QLocale
from PyQt6.QtGui import QValidator

class DecimalValidator(QValidator):
    def validate(self, input_str, pos):
        if not input_str:
            return (QValidator.State.Acceptable, input_str, pos)
        
        # Allow negative sign only at the start
        if input_str.startswith('-'):
            input_str = input_str[1:]
        
        # Split by decimal point
        parts = input_str.split('.')
        
        # If more than one decimal point, invalid
        if len(parts) > 2:
            return (QValidator.State.Invalid, input_str, pos)
        
        # Check each part is a valid number
        for part in parts:
            if not part.isdigit() and part != '':
                return (QValidator.State.Invalid, input_str, pos)
        
        return (QValidator.State.Acceptable, input_str, pos)

class LashingInput(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameStyle(QFrame.Shape.Box)
        self.setLineWidth(1)
        
        layout = QHBoxLayout(self)
        
        # Left column
        left_column = QVBoxLayout()
        self.add_input_field(left_column, "Angle α (deg):", "alpha")
        self.add_input_field(left_column, "Angle β (deg):", "beta")
        self.add_input_field(left_column, "Breaking Strength:", "breaking_strength")
        left_column.addStretch()
        
        # Right column
        right_column = QVBoxLayout()
        self.add_input_field(right_column, "Side:", "side", is_combo=True)
        self.add_input_field(right_column, "Direction:", "direction", is_combo=True)
        right_column.addStretch()
        
        # Remove button
        remove_btn = QPushButton("Remove")
        remove_btn.clicked.connect(self.remove_self)
        right_column.addWidget(remove_btn)
        
        layout.addLayout(left_column)
        layout.addLayout(right_column)
    
    def add_input_field(self, layout, label_text, field_name, is_combo=False):
        container = QWidget()
        container_layout = QVBoxLayout(container)
        
        label = QLabel(label_text)
        label.setFont(QFont('Arial', 10))
        container_layout.addWidget(label)
        
        if is_combo:
            field = QComboBox()
            if field_name == "side":
                field.addItems(["Front (F)", "Right (R)", "Left (L)", "Aft (A)"])
            elif field_name == "direction":
                field.addItems(["R", "L"])
                field.currentTextChanged.connect(self.update_leaning_toward)
        else:
            field = QLineEdit()
            field.setValidator(QDoubleValidator())
        
        field.setFont(QFont('Arial', 10))
        field.setMinimumHeight(25)
        setattr(self, field_name, field)
        container_layout.addWidget(field)
        
        layout.addWidget(container)
    
    def update_leaning_toward(self, direction):
        self.leaningToward = direction
    
    def remove_self(self):
        self.deleteLater()

class LashingPositionInput(QFrame):
    def __init__(self, lashing_number, lashing_input):
        super().__init__()
        self.setFrameStyle(QFrame.Shape.Box | QFrame.Shadow.Raised)
        self.setLineWidth(2)
        self.lashing_input = lashing_input  # Store reference to the lashing input
        self.lashing_number = lashing_number  # Store the lashing number
        
        layout = QHBoxLayout()
        
        # Add lashing number label
        number_label = QLabel(f"Lashing {lashing_number}")
        number_label.setFont(QFont('Arial', 12, QFont.Weight.Bold))
        layout.addWidget(number_label)
        
        # Add original parameters
        params_label = QLabel(f"α: {lashing_input.alpha.text()}° β: {lashing_input.beta.text()}° "
                            f"BS: {lashing_input.breaking_strength.text()}kN Side: {lashing_input.side.currentText()} "
                            f"Direction: {lashing_input.direction.currentText()}")
        params_label.setFont(QFont('Arial', 10))
        layout.addWidget(params_label)
        
        # Add position input fields
        self.x = QLineEdit()
        self.y = QLineEdit()
        self.z = QLineEdit()
        
        # Set validators
        self.x.setValidator(QDoubleValidator())
        self.y.setValidator(QDoubleValidator())
        self.z.setValidator(QDoubleValidator())
        
        # Add labels and fields
        layout.addWidget(QLabel("X:"))
        layout.addWidget(self.x)
        layout.addWidget(QLabel("Y:"))
        layout.addWidget(self.y)
        layout.addWidget(QLabel("Z:"))
        layout.addWidget(self.z)
        
        self.setLayout(layout)
        
        # Connect textChanged signals to update loadPosition
        self.x.textChanged.connect(self.update_load_position)
        self.y.textChanged.connect(self.update_load_position)
        self.z.textChanged.connect(self.update_load_position)
    
    def update_load_position(self):
        try:
            x = float(self.x.text()) if self.x.text() else 0
            y = float(self.y.text()) if self.y.text() else 0
            z = float(self.z.text()) if self.z.text() else 0
            
            # Update the lashing input's loadPosition
            self.lashing_input.loadPosition = [x, y, z]
            
            # Get the SecondPage instance through the widget hierarchy
            current = self
            while current and not isinstance(current, SecondPage):
                current = current.parent()
            
            if current and hasattr(current, 'position_values'):
                # Store the values in the position_values dictionary
                current.position_values[self.lashing_number] = {
                    'x': f"{x:.6f}".rstrip('0').rstrip('.') if '.' in f"{x:.6f}" else f"{x:.0f}",
                    'y': f"{y:.6f}".rstrip('0').rstrip('.') if '.' in f"{y:.6f}" else f"{y:.0f}",
                    'z': f"{z:.6f}".rstrip('0').rstrip('.') if '.' in f"{z:.6f}" else f"{z:.0f}"
                }
        except ValueError:
            pass

class SecondPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window  # Store reference to main window
        self.position_values = {}  # Dictionary to store position values
        layout = QHBoxLayout()  # Changed to horizontal layout like calculator page
        
        # Left side - Input sections
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # Create scroll area for inputs
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        left_layout.addWidget(scroll)
        
        # Create content widget
        content_widget = QWidget()
        scroll.setWidget(content_widget)
        self.content_layout = QVBoxLayout(content_widget)
        
        # Add title
        title = QLabel("Lashing Positions")
        title.setFont(QFont('Arial', 24))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addWidget(title)
        
        # Add description
        desc = QLabel("Enter position coordinates for each lashing (in meters)")
        desc.setFont(QFont('Arial', 14))
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.content_layout.addWidget(desc)
        
        # Add auto lash checkbox at the top
        auto_lash_layout = QHBoxLayout()
        self.auto_lash_checkbox = QCheckBox("Auto Lash")
        self.auto_lash_checkbox.setFont(QFont('Arial', 12))
        self.auto_lash_checkbox.stateChanged.connect(self.autolash)
        auto_lash_layout.addWidget(self.auto_lash_checkbox)
        auto_lash_layout.addStretch()
        self.content_layout.addLayout(auto_lash_layout)
        
        # Add spacing
        self.content_layout.addSpacing(20)
        
        # Create group box for lashing positions
        group = QGroupBox("Lashing Positions")
        group.setFont(QFont('Arial', 14))
        group_layout = QVBoxLayout()
        
        # Container for position inputs
        self.position_container = QWidget()
        self.position_layout = QVBoxLayout(self.position_container)
        group_layout.addWidget(self.position_container)
        
        group.setLayout(group_layout)
        self.content_layout.addWidget(group)
        
        # Add test mode button
        test_btn = QPushButton("Test Mode (Random Positions)")
        test_btn.setFont(QFont('Arial', 14))
        test_btn.clicked.connect(self.test_mode)
        test_btn.setMinimumHeight(50)
        self.content_layout.addWidget(test_btn)
        
        # Add tipping analysis button
        tipping_btn = QPushButton("Tipping Analysis")
        tipping_btn.setFont(QFont('Arial', 14))
        tipping_btn.clicked.connect(self.perform_tipping_analysis)
        tipping_btn.setMinimumHeight(50)
        self.content_layout.addWidget(tipping_btn)
        
        # Add results text area
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setFont(QFont('Arial', 12))
        self.results_text.setMinimumHeight(100)
        self.content_layout.addWidget(self.results_text)
        
        # Add some spacing
        self.content_layout.addStretch()
        
        # Right side - Image display
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        # First image label (lashingPic.png)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(350, 350)
        self.image_label.setStyleSheet("border: 1px solid black;")
        right_layout.addWidget(self.image_label)
        
        # Add first image description
        image_desc = QLabel("Lashing Configuration Diagram")
        image_desc.setFont(QFont('Arial', 14))
        image_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(image_desc)
        
        # Add spacing between images
        right_layout.addSpacing(20)
        self.autolashedList = []
        
        # Second image label (dirs.png)
        self.dirs_image_label = QLabel()
        self.dirs_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dirs_image_label.setMinimumSize(350, 350)
        self.dirs_image_label.setStyleSheet("border: 1px solid black;")
        right_layout.addWidget(self.dirs_image_label)
        
        # Add second image description
        dirs_image_desc = QLabel("Direction Reference Diagram")
        dirs_image_desc.setFont(QFont('Arial', 14))
        dirs_image_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(dirs_image_desc)
        
        # Add stretch to push content to top
        right_layout.addStretch()
        
        # Add both sides to main layout
        layout.addWidget(left_widget, stretch=2)
        layout.addWidget(right_widget, stretch=1)
        
        self.setLayout(layout)
        
        # Create position inputs for existing lashings
        self.update_lashing_positions()
        
        # Load both images
        self.load_image("pics/lashingPic.png")
        self.load_dirs_image("pics/dirs.png")
    
    def load_image(self, image_path):
        try:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    350, 350,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.image_label.setPixmap(scaled_pixmap)
            else:
                self.image_label.setText("Image not found")
        except Exception as e:
            self.image_label.setText(f"Error loading image: {str(e)}")
    
    def load_dirs_image(self, image_path):
        try:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    350, 350,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.dirs_image_label.setPixmap(scaled_pixmap)
            else:
                self.dirs_image_label.setText("Image not found")
        except Exception as e:
            self.dirs_image_label.setText(f"Error loading image: {str(e)}")
    
    def update_lashing_positions(self):
        # Clear existing position inputs
        for i in reversed(range(self.position_layout.count())):
            widget = self.position_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # Add position inputs for each lashing
        lashing_count = 0
        for i in range(self.main_window.lashing_layout.count()):
            widget = self.main_window.lashing_layout.itemAt(i).widget()
            if isinstance(widget, LashingInput):
                lashing_count += 1
                position_input = LashingPositionInput(lashing_count, widget)
                
                # Restore saved position values if they exist
                if lashing_count in self.position_values:
                    saved_values = self.position_values[lashing_count]
                    position_input.x.setText(saved_values['x'])
                    position_input.y.setText(saved_values['y'])
                    position_input.z.setText(saved_values['z'])
                
                self.position_layout.addWidget(position_input)
        
        # Add stretch at the end
        self.position_layout.addStretch()
    
    def perform_tipping_analysis(self):
        # Get the lashings list from the main window
        lashings = []
        for i in range(self.main_window.lashing_layout.count()):
            widget = self.main_window.lashing_layout.itemAt(i).widget()
            if isinstance(widget, LashingInput):
                try:
                    alpha = float(widget.alpha.text())
                    beta = float(widget.beta.text())
                    breaking_strength = float(widget.breaking_strength.text())
                    # Extract friction coefficient from the selected text
                    friction_text = self.main_window.friction_coeff.currentText()
                    friction_coeff = float(friction_text.split()[0])  # Get the first number from the text
                    ls.Lashing.lashDict['frictionCoefficient'] = friction_coeff
                    ls.Lashing.lashDict['breakingStrength'] = breaking_strength
                    side = widget.side.currentText()[0]  # Get first letter (F, R, L, A)
                    
                    # Create Lashing object
                    lashing = ls.Lashing(
                        alpha=alpha,
                        beta=beta,
                        BreakingStrength=breaking_strength,
                        FrictionCoefficient=friction_coeff,
                        RelativeSide=side,
                        LoadPosition=widget.loadPosition  # Use the stored position
                    )
                    
                    lashings.append(lashing)


                except :
                    print('You did not specify any coordinates for the lashing')
        

        if self.auto_lash_checkbox.isChecked() == True:
            lashings = self.autolashedList

        # Convert forces to spherical coordinates for each lashing
        for lashing in lashings:
            sphericalCoords.convertForceToSpherical(lashing)
        
        # Create a string to capture the output
        import io
        from contextlib import redirect_stdout
        f = io.StringIO()
        
        # Call checkTipping function and capture its output
        with redirect_stdout(f):
            sphericalCoords.checktipping(self.main_window.load, lashings)
        
        # Get the captured output
        result = f.getvalue()
        
        # Display results in the text area
        self.results_text.setText(result)

    def test_mode(self):
        # Generate random positions for each lashing
        for i in range(self.position_layout.count()):
            widget = self.position_layout.itemAt(i).widget()
            if isinstance(widget, LashingPositionInput):
                # Get load dimensions from main window
                dimx = float(self.main_window.dimx.text())
                dimy = float(self.main_window.dimy.text())
                dimz = float(self.main_window.dimz.text())
                
                # Generate random positions within load dimensions
                widget.x.setText(f"{random.uniform(0, dimx):.2f}")
                widget.y.setText(f"{random.uniform(0, dimy):.2f}")
                widget.z.setText(f"{random.uniform(0, dimz):.2f}")
                
                # Set leaningtoward based on direction
                lashing_input = widget.lashing_input
                lashing_input.leaningtoward = lashing_input.direction.currentText()
        
        # Show message
        msg = QMessageBox()
        msg.setWindowTitle("Test Mode")
        msg.setText("Generated random positions for all lashings")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.exec()

    def save_to_pdf(self):
        try:
            # Get the lashings list from the main window
            lashings_data = []  # Store raw lashing data for LaTeX report
            for i in range(self.main_window.lashing_layout.count()):
                widget = self.main_window.lashing_layout.itemAt(i).widget()
                if isinstance(widget, LashingInput):
                    try:
                        # Store raw lashing data
                        lashings_data.append({
                            'alpha': float(widget.alpha.text()),
                            'beta': float(widget.beta.text()),
                            'breaking_strength': float(widget.breaking_strength.text()),
                            'side': widget.side.currentText()[0],  # Get first letter (F, R, L, A)
                            'position': widget.loadPosition
                        })
                    except ValueError:
                        print('Value error')
            
            # Generate LaTeX report with existing data
            latex_report.generate_latex_report(
                self.main_window.load.dimx,
                self.main_window.load.dimy,
                self.main_window.load.dimz,
                self.main_window.load.mass,
                self.main_window.load.slope,
                int(self.main_window.wind_force.currentText()),
                self.main_window.load.fcofl,
                lashings_data,
                self.results_text.toPlainText()  # Use the existing results from the text area
            )
            
            # Show success message
            msg = QMessageBox()
            msg.setWindowTitle("Success")
            msg.setText("Report has been generated as 'lashing_report.tex'")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.exec()
            
        except Exception as e:
            # Show error message
            msg = QMessageBox()
            msg.setWindowTitle("Error")
            msg.setText(f"Error generating report: {str(e)}")
            msg.setIcon(QMessageBox.Icon.Critical)
            msg.exec()

    def autolash(self, state):
        autoList = []
        if state == Qt.CheckState.Checked.value:
            # Auto lash logic will be implemented here
            print(ff.Forces.required_lashings)
            load = self.main_window.load
            print(load.dimx)
            
            for i in range(ff.Forces.required_lashings['F']):
                l = ls.Lashing(alpha=45,beta=45,BreakingStrength=ll.lashD['breakingStrength'],FrictionCoefficient=ll.lashD['frictionCoefficient'],RelativeSide='F',\
                               groundPosition = np.array([0,0,0]),
                               LoadPosition = np.array([i*load.dimx/ff.Forces.required_lashings['F'],0,load.dimz/2]) )
                autoList.append(l)
                
            for i in range(ff.Forces.required_lashings['R']):
                l = ls.Lashing(alpha=45,beta=45,BreakingStrength=ll.lashD['breakingStrength'],FrictionCoefficient=ls.Lashing.lashDict['frictionCoefficient'],RelativeSide='R',\
                               groundPosition = np.array([0,0,0]),\
                               LoadPosition = np.array([load.dimx,-1*i*load.dimy/ff.Forces.required_lashings['R'],load.dimz/2]) )  
                autoList.append(l)
            for i in range(ff.Forces.required_lashings['A']):
                l = ls.Lashing(alpha=45,beta=45,BreakingStrength=ll.lashD['breakingStrength'],FrictionCoefficient=ls.Lashing.lashDict['frictionCoefficient'],RelativeSide='A',\
                               groundPosition = np.array([0,0,0]),\
                               LoadPosition=np.array([load.dimx-i*load.dimx/ff.Forces.required_lashings['A'],-1*load.dimy,load.dimz/2]) )  
                autoList.append(l)
            for i in range(ff.Forces.required_lashings['L']):
                l = ls.Lashing(alpha=45,beta=45,BreakingStrength=ll.lashD['breakingStrength'],FrictionCoefficient=ls.Lashing.lashDict['frictionCoefficient'],RelativeSide='L',\
                               groundPosition = np.array([0,0,0]),\
                               LoadPosition=np.array([0,-1*load.dimy+1*i*load.dimy/ff.Forces.required_lashings['L'],load.dimz/2]) )                  
                print(l.LoadPosition)
                autoList.append(l)
            self.autolashedList = autoList
            ll.lashD['lashes'] = autoList


            # Clear existing position inputs
            for i in reversed(range(self.position_layout.count())):
                widget = self.position_layout.itemAt(i).widget()
                if widget:
                    widget.deleteLater()
            
            # Display autoList objects in the second page
            lashing_count = 0
            for lashing in autoList:
                lashing_count += 1
                # Create a temporary LashingInput for display purposes
                temp_widget = LashingInput()
                temp_widget.alpha.setText("45")
                temp_widget.beta.setText("45")
                temp_widget.breaking_strength.setText(str(ls.Lashing.lashDict['breakingStrength']))
                temp_widget.side.setCurrentText(lashing.RelativeSide)
                
                position_input = LashingPositionInput(lashing_count, temp_widget)
                # Set the position values from the autoList lashing
                try:
                    position_input.x.setText(f"{lashing.LoadPosition[0]}")
                    position_input.y.setText(f"{lashing.LoadPosition[1]}")
                    position_input.z.setText(f"{lashing.LoadPosition[2]}")
                except:
                    print('Error')
                self.position_layout.addWidget(position_input)
            
            # Add stretch at the end
            self.position_layout.addStretch()
            
            # Show success message
            msg = QMessageBox()
            msg.setWindowTitle("Auto Lash")
            msg.setText("Lashing positions have been automatically set")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.exec()
        else:
            # Reset any auto lash changes
            self.update_lashing_positions()  # Restore original positions

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lashing Calculator")
        self.setMinimumSize(1400, 800)
        
        # Create central widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        
        # Create stacked widget for pages
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)
        
        # Create pages
        self.calculator_page = self.create_calculator_page()
        self.second_page = SecondPage(self)  # Pass self to access lashing_layout
        
        # Add pages to stacked widget
        self.stacked_widget.addWidget(self.calculator_page)
        self.stacked_widget.addWidget(self.second_page)
        
        # Create menu bar
        self.create_menu_bar()
        
        # Load all images
        self.load_image("pics/lashingPic.png")
        self.load_dirs_image("pics/dirs.png")
        self.load_third_image("pics/accels.png")  # Replace with your image path
    
    def create_menu_bar(self):
        menubar = self.menuBar()
        
        # Create File menu
        file_menu = menubar.addMenu('File')
        
        # Add actions to switch pages
        calculator_action = QAction('Calculator', self)
        calculator_action.triggered.connect(self.switch_to_calculator)
        file_menu.addAction(calculator_action)
        
        positions_action = QAction('Lashing Positions', self)
        positions_action.triggered.connect(self.switch_to_positions)
        file_menu.addAction(positions_action)
    
    def switch_to_calculator(self):
        self.stacked_widget.setCurrentWidget(self.calculator_page)
    
    def switch_to_positions(self):
        # Update position inputs when switching to positions page
        self.second_page.update_lashing_positions()
        self.stacked_widget.setCurrentWidget(self.second_page)
    
    def create_calculator_page(self):
        # Create widget for calculator page
        calculator_page = QWidget()
        layout = QHBoxLayout(calculator_page)
        
        # Left side - Input sections
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        # Create scroll area for inputs
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        left_layout.addWidget(scroll)
        
        # Create content widget
        content_widget = QWidget()
        scroll.setWidget(content_widget)
        content_layout = QVBoxLayout(content_widget)
        
        # Add title
        title = QLabel("Lashing Calculator")
        title.setFont(QFont('Arial', 24))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(title)
        
        # Add input sections
        self.create_load_section(content_layout)
        self.create_environment_section(content_layout)
        self.create_lashing_section(content_layout)
        
        # Add test mode button
        test_btn = QPushButton("Test Mode (Random Values)")
        test_btn.setFont(QFont('Arial', 14))
        test_btn.clicked.connect(self.test_mode)
        test_btn.setMinimumHeight(50)
        content_layout.addWidget(test_btn)
        
        # Add calculate button
        calculate_btn = QPushButton("Calculate")
        calculate_btn.setFont(QFont('Arial', 14))
        calculate_btn.clicked.connect(self.calculate)
        calculate_btn.setMinimumHeight(50)
        content_layout.addWidget(calculate_btn)
        
        # Add result display
        self.result_label = QLabel("")
        self.result_label.setFont(QFont('Arial', 16))
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.result_label.setWordWrap(True)
        content_layout.addWidget(self.result_label)
        
        # Add some spacing
        content_layout.addStretch()
        
        # Right side - Image display
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(20)  # Set consistent spacing between all items
        
        # First image and label
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(350, 350)
        self.image_label.setStyleSheet("border: 1px solid black;")
        right_layout.addWidget(self.image_label)
        
        image_desc = QLabel("Lashing Configuration Diagram")
        image_desc.setFont(QFont('Arial', 14))
        image_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(image_desc)
        
        # Second image and label
        self.dirs_image_label = QLabel()
        self.dirs_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dirs_image_label.setMinimumSize(350, 350)
        self.dirs_image_label.setStyleSheet("border: 1px solid black;")
        right_layout.addWidget(self.dirs_image_label)
        
        dirs_image_desc = QLabel("Direction Reference Diagram")
        dirs_image_desc.setFont(QFont('Arial', 14))
        dirs_image_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(dirs_image_desc)
        
        # Third image and label
        self.third_image_label = QLabel()
        self.third_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.third_image_label.setMinimumSize(350, 350)
        self.third_image_label.setStyleSheet("border: 1px solid black;")
        right_layout.addWidget(self.third_image_label)
        
        third_image_desc = QLabel("Additional Reference Diagram")
        third_image_desc.setFont(QFont('Arial', 14))
        third_image_desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(third_image_desc)
        
        # Add stretch to push content to top
        right_layout.addStretch()
        
        # Add both sides to main layout
        layout.addWidget(left_widget, stretch=2)
        layout.addWidget(right_widget, stretch=1)
        
        return calculator_page
    
    def create_load_section(self, layout):
        group = QGroupBox("Load Specifications")
        group.setFont(QFont('Arial', 14))
        group_layout = QVBoxLayout()
        
        # Create grid for load inputs
        load_grid = QWidget()
        load_layout = QHBoxLayout(load_grid)
        
        # Left column
        left_column = QVBoxLayout()
        self.add_input_field(left_column, "Width (m- x direction):", "dimx")
        self.add_input_field(left_column, "Length (m- y direction):", "dimy")
        left_column.addStretch()
        
        # Right column
        right_column = QVBoxLayout()
        self.add_input_field(right_column, "Height (m- z direction):", "dimz")
        self.add_input_field(right_column, "Mass (tonnes):", "mass")
        right_column.addStretch()
        
        load_layout.addLayout(left_column)
        load_layout.addLayout(right_column)
        group_layout.addWidget(load_grid)
        group.setLayout(group_layout)
        layout.addWidget(group)
    
    def create_environment_section(self, layout):
        group = QGroupBox("Environmental Conditions")
        group.setFont(QFont('Arial', 14))
        group_layout = QVBoxLayout()
        
        # Create grid for environment inputs
        env_grid = QWidget()
        env_layout = QHBoxLayout(env_grid)
        
        # Left column
        left_column = QVBoxLayout()
        self.add_input_field(left_column, "Slope (degrees):", "slope")
        self.add_input_field(left_column, "Friction Coefficient:", "friction_coeff", is_combo=True)
        left_column.addStretch()
        
        # Right column
        right_column = QVBoxLayout()
        self.add_input_field(right_column, "Wind Force (Beaufort):", "wind_force", is_combo=True)
        right_column.addStretch()
        
        env_layout.addLayout(left_column)
        env_layout.addLayout(right_column)
        group_layout.addWidget(env_grid)
        
        # Add radio button for additional inputs
        self.show_additional_inputs = QRadioButton("Show Additional Inputs")
        self.show_additional_inputs.setFont(QFont('Arial', 12))
        self.show_additional_inputs.toggled.connect(self.toggle_additional_inputs)
        group_layout.addWidget(self.show_additional_inputs)
        
        # Create hidden section for additional inputs
        self.additional_inputs_group = QGroupBox("Additional Inputs")
        self.additional_inputs_group.setFont(QFont('Arial', 12))
        self.additional_inputs_group.setVisible(False)
        additional_layout = QVBoxLayout()
        
        # Create grid for additional inputs
        additional_grid = QWidget()
        additional_grid_layout = QHBoxLayout(additional_grid)
        
        # Left column for additional inputs
        additional_left = QVBoxLayout()
        self.add_input_field(additional_left, "Turning Radius (m):", "turning_radius")
        self.add_input_field(additional_left, "Velocity (km/h):", "velocity")
        additional_left.addStretch()
        
        # Right column for additional inputs
        additional_right = QVBoxLayout()
        self.add_input_field(additional_right, "Brake Acceleration (m/s²):", "brake_acceleration")
        self.add_input_field(additional_right, "Acceleration (m/s²):", "acceleration")
        additional_right.addStretch()
        
        additional_grid_layout.addLayout(additional_left)
        additional_grid_layout.addLayout(additional_right)
        additional_layout.addWidget(additional_grid)
        self.additional_inputs_group.setLayout(additional_layout)
        group_layout.addWidget(self.additional_inputs_group)
        
        group.setLayout(group_layout)
        layout.addWidget(group)
        
        # Store original forcedict values
        self.original_forcedict = ff.Forces.forceDict.copy()
    
    def toggle_additional_inputs(self, checked):
        self.additional_inputs_group.setVisible(checked)
        if checked:
            # When showing additional inputs, update existing forcedict values
            try:
                # Update existing keys in forcedict with new values
                ff.Forces.forceDict['breakAccel'] = float(self.brake_acceleration.text())   # Convert to m/s²
                ff.Forces.forceDict['Accel'] = float(self.acceleration.text())  # Convert to m/s²
                # Calculate cornering acceleration from velocity and turning radius
                velocity = float(self.velocity.text())
                velocity = velocity*0.277
                turning_radius = float(self.turning_radius.text())
                if turning_radius > 0:  # Avoid division by zero
                    ff.Forces.forceDict['Cornering'] = (velocity ** 2) / turning_radius
                else:
                    ff.Forces.forceDict['Cornering'] = 0.0
            except ValueError:
                # If any values are invalid, use default values
                ff.Forces.forceDict['breakAccel'] = 0.8 * 9.81  # Default 0.8g
                ff.Forces.forceDict['Accel'] = 0.5 * 9.81  # Default 0.5g
                ff.Forces.forceDict['Cornering'] = 0.5 * 9.81  # Default 0.5g
        else:
            # When hiding additional inputs, restore original values
            ff.Forces.forceDict['breakAccel'] = 0.8 * 9.81  # Original 0.8g
            ff.Forces.forceDict['Accel'] = 0.5 * 9.81  # Original 0.5g
            ff.Forces.forceDict['Cornering'] = 0.5 * 9.81  # Original 0.5g
    
    def create_lashing_section(self, layout):
        group = QGroupBox("Lashing Configuration")
        group.setFont(QFont('Arial', 14))
        group_layout = QVBoxLayout()
        
        # Container for lashing inputs
        self.lashing_container = QWidget()
        self.lashing_layout = QVBoxLayout(self.lashing_container)
        group_layout.addWidget(self.lashing_container)
        
        # Add first lashing input
        self.add_lashing_input()
        
        # Add button to add more lashings
        add_lashing_btn = QPushButton("Add Another Lashing")
        add_lashing_btn.clicked.connect(self.add_lashing_input)
        group_layout.addWidget(add_lashing_btn)
        
        group.setLayout(group_layout)
        layout.addWidget(group)
    
    def add_lashing_input(self):
        # Create new lashing input widget
        lashing_input = LashingInput()
        
        # If this is not the first lashing, copy values from the first one
        if self.lashing_layout.count() > 0:
            first_lashing = self.lashing_layout.itemAt(0).widget()
            lashing_input.alpha.setText(first_lashing.alpha.text())
            lashing_input.beta.setText(first_lashing.beta.text())
            lashing_input.breaking_strength.setText(first_lashing.breaking_strength.text())
            ll.lashD['frictionCoefficient'] = first_lashing.friction_coeff.currentText()
            ll.lashD['breakingStrength'] = first_lashing.breaking_strength.text()
            lashing_input.side.setCurrentText(first_lashing.side.currentText())
        
        # Add to layout
        self.lashing_layout.addWidget(lashing_input)
        
        # Add remove button if this is not the first lashing
        if self.lashing_layout.count() > 1:
            remove_btn = QPushButton("Remove")
            remove_btn.clicked.connect(lambda: self.remove_lashing_input(lashing_input, remove_btn))
            self.lashing_layout.addWidget(remove_btn)
    
    def remove_lashing_input(self, lashing_input, remove_btn):
        lashing_input.deleteLater()
        remove_btn.deleteLater()
    
    def add_input_field(self, layout, label_text, field_name, is_combo=False):
        container = QWidget()
        container_layout = QVBoxLayout(container)
        
        label = QLabel(label_text)
        label.setFont(QFont('Arial', 12))
        container_layout.addWidget(label)
        
        if is_combo:
            field = QComboBox()
            if field_name == "wind_force":
                field.addItems([str(i) for i in range(13)])  # Beaufort scale 0-12
            elif field_name == "friction_coeff":
                # Common friction coefficients for different materials
                field.addItems([
                    "0.8 (Rubber – steel, dry)",
                    "0.6 (Rubber – steel, wet)",
                    "0.4 (Timber – timber, wet or dry)",
                    "0.3 (Steel – timber or steel – rubber)",
                    "0.2 (Steel – wood)",
                    "0.1 (Steel – steel, dry)",
                    "0.0 (Steel – steel, wet)"
                ])
        else:
            field = QLineEdit()
            # No validation, no formatting - allow any input
            if field_name in ["dimx", "dimy", "dimz", "mass", "slope"]:
                pass  # No validation or formatting
        
        field.setFont(QFont('Arial', 12))
        field.setMinimumHeight(30)
        setattr(self, field_name, field)
        container_layout.addWidget(field)
        
        layout.addWidget(container)
    
    def calculate(self):
        try:
            # Get load parameters
            dimx = float(self.dimx.text())
            dimy = float(self.dimy.text())
            dimz = float(self.dimz.text())
            mass = float(self.mass.text())  # Convert tonnes to kg for calculations
            
            # Create Load object and store it
            self.load = ld.Load(dimx, dimy, dimz, mass)
            print(self.load.weight)
            
            # Get environmental parameters
            slope = float(self.slope.text())
            wind_force = int(self.wind_force.currentText())
            # Extract friction coefficient from the selected text
            friction_text = self.friction_coeff.currentText()
            friction_coeff = float(friction_text.split()[0])
            ll.lashD['frictionCoefficient'] = friction_coeff
            # Get the first number from the text
            self.load.fcofl = friction_coeff
            self.load.slope = slope
            
            # Get additional parameters if they are visible and have values
            if self.show_additional_inputs.isChecked():
                try:
                    # Update existing keys in forcedict with new values
                    ff.Forces.forceDict['breakAccel'] = float(self.brake_acceleration.text())  # Convert to m/s²
                    ff.Forces.forceDict['Accel'] = float(self.acceleration.text())   # Convert to m/s²
                    # Calculate cornering acceleration from velocity and turning radius
                    velocity = float(self.velocity.text())
                    velocity = velocity*0.277
                    turning_radius = float(self.turning_radius.text())
                    if turning_radius > 0:  # Avoid division by zero
                        ff.Forces.forceDict['Cornering'] = (velocity ** 2) / turning_radius
                        print('cornering',ff.Forces.forceDict['Cornering'])
                    else:
                        ff.Forces.forceDict['Cornering'] = 0.0
                except ValueError:
                    # If any values are invalid, use default values
                    ff.Forces.forceDict['breakAccel'] = 0.8 * 9.81  # Default 0.8g
                    ff.Forces.forceDict['Accel'] = 0.5 * 9.81  # Default 0.5g
                    ff.Forces.forceDict['Cornering'] = 0.5 * 9.81  # Default 0.5g
            else:
                # Reset to default values if additional inputs are hidden
                ff.Forces.forceDict.update(self.original_forcedict)
            
            # Create Wind and Forces objects
            wind = ff.Wind(self.load, wind_force)
            forces = ff.Forces(self.load, slope, wind)
            
            # Get lashing parameters and create Lashing objects
            lashings = []
            lashings_data = []  # Store raw lashing data for LaTeX report
            for i in range(self.lashing_layout.count()):
                widget = self.lashing_layout.itemAt(i).widget()
                if isinstance(widget, LashingInput):
                    try:
                        alpha = float(widget.alpha.text())
                        beta = float(widget.beta.text())
                        breaking_strength = float(widget.breaking_strength.text())
                        side = widget.side.currentText()[0]  # Get first letter (F, R, L, A)
                        ll.lashD['breakingStrength'] = breaking_strength
                        # Store raw lashing data
                        lashings_data.append({
                            'alpha': alpha,
                            'beta': beta,
                            'breaking_strength': breaking_strength,
                            'side': side
                        })
                        
                        # Create Lashing object
                        lashing = ls.Lashing(
                            alpha=alpha,
                            beta=beta,
                            BreakingStrength=breaking_strength,
                            FrictionCoefficient=friction_coeff,
                            RelativeSide=side
                        )
                        lashings.append(lashing)
                        print(lashing.fx,lashing.fy)
                    except ValueError as e:
                        raise ValueError(f"Invalid input in lashing {i+1}: {str(e)}")
            
            # Perform calculations
            transverse_result = []
            longitudinal_result = []
            
            # Capture print output from calculations
            import io
            from contextlib import redirect_stdout
            
            # Transverse sliding calculation
            f = io.StringIO()
            with redirect_stdout(f):
                calcs.transverseSliding(self.load, lashings, forces)
            transverse_result = f.getvalue().split('\n')
            
            # Longitudinal sliding calculation
            f = io.StringIO()
            with redirect_stdout(f):
                calcs.longtidunalSliding(self.load, lashings, forces)
            longitudinal_result = f.getvalue().split('\n')
            
            # Generate LaTeX report with raw input values
            latex_report.generate_latex_report(
                dimx, dimy, dimz, mass,
                slope, wind_force, friction_coeff,
                lashings_data,
                transverse_result,
                longitudinal_result
            )
            
            # Format the result
            result = (
                f"Calculation Results:\n\n"
                f"Transverse Sliding Analysis:\n"
            )
            
            # Add transverse sliding results
            for line in transverse_result:
                if line.strip():
                    result += f"  {line}\n"
            
            result += "\nLongitudinal Sliding Analysis:\n"
            # Add longitudinal sliding results
            for line in longitudinal_result:
                if line.strip():
                    result += f"  {line}\n"
            
            result += "\nLaTeX report has been generated as 'lashing_report.tex'"
            self.result_label.setText(result)
            
        except ValueError as e:
            self.result_label.setText(f"Error: Please check your input values\n{str(e)}")
        except Exception as e:
            self.result_label.setText(f"Unexpected error: {str(e)}")

    def load_image(self, image_path):
        try:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                # Scale the image to a fixed size while maintaining aspect ratio
                scaled_pixmap = pixmap.scaled(
                    350, 350,  # Increased from 280 to 350 pixels
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.image_label.setPixmap(scaled_pixmap)
            else:
                self.image_label.setText("Image not found")
        except Exception as e:
            self.image_label.setText(f"Error loading image: {str(e)}")
    
    def load_dirs_image(self, image_path):
        try:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    350, 350,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.dirs_image_label.setPixmap(scaled_pixmap)
            else:
                self.dirs_image_label.setText("Image not found")
        except Exception as e:
            self.dirs_image_label.setText(f"Error loading image: {str(e)}")

    def load_third_image(self, image_path):
        try:
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    350, 350,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.third_image_label.setPixmap(scaled_pixmap)
            else:
                self.third_image_label.setText("Image not found")
        except Exception as e:
            self.third_image_label.setText(f"Error loading image: {str(e)}")

    def test_mode(self):
        # Generate random load dimensions and mass
        self.dimx.setText(f"{random.uniform(1, 10):.2f}")
        self.dimy.setText(f"{random.uniform(1, 10):.2f}")
        self.dimz.setText(f"{random.uniform(1, 10):.2f}")
        self.mass.setText(f"{random.uniform(100, 1000):.2f}")
        
        # Generate random environmental conditions
        self.slope.setText(f"{random.uniform(0, 15):.2f}")
        self.friction_coeff.setCurrentText(f"{random.uniform(0.1, 0.5):.2f}")
        self.wind_force.setCurrentIndex(random.randint(0, 12))
        
        # Generate random lashing configurations
        num_lashings = random.randint(2, 6)  # Random number of lashings between 2 and 6
        
        # Clear existing lashings
        while self.lashing_layout.count():
            item = self.lashing_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add new random lashings
        for _ in range(num_lashings):
            lashing_input = LashingInput()
            
            # Random angles
            lashing_input.alpha.setText(f"{random.uniform(20, 70):.2f}")
            lashing_input.beta.setText(f"{random.uniform(20, 70):.2f}")
            
            # Random breaking strength
            lashing_input.breaking_strength.setText(f"{random.uniform(5, 20):.2f}")
            
            # Random side and direction
            sides = ["Front (F)", "Right (R)", "Left (L)", "Aft (A)"]
            lashing_input.side.setCurrentText(random.choice(sides))
            lashing_input.direction.setCurrentText(random.choice(["R", "L"]))
            
            self.lashing_layout.addWidget(lashing_input)
        
        # Show message
        msg = QMessageBox()
        msg.setWindowTitle("Test Mode")
        msg.setText(f"Generated random configuration with {num_lashings} lashings")
        msg.setIcon(QMessageBox.Icon.Information)
        msg.exec()

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main() 