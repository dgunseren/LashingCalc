import tkinter as tk
from tkinter import ttk, messagebox
from collections import Counter

class Ground_Pressure_Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Ground Pressure Calculator")

        # Configure grid layout to expand with window size
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)

        # Create frames for inputs and outputs
        self.input_frame = ttk.LabelFrame(self, text="Inputs")
        self.input_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.output_frame = ttk.LabelFrame(self, text="Outputs")
        self.output_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        # Configure grid layout for input and output frames
        self.input_frame.grid_columnconfigure(0, weight=1)
        self.input_frame.grid_columnconfigure(1, weight=1)
        self.output_frame.grid_columnconfigure(0, weight=1)

        # Manufacturer dropdown
        self.manufacturer_label = tk.Label(self.input_frame, text="Manufacturer")
        self.manufacturer_label.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.manufacturer = tk.StringVar()
        self.manufacturer_dropdown = ttk.Combobox(self.input_frame, textvariable=self.manufacturer)
        self.manufacturer_dropdown['values'] = ("Scheuerle", "Goldhofer")
        self.manufacturer_dropdown.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        self.manufacturer_dropdown.bind("<<ComboboxSelected>>", self.update_transporter_options)

        # Transporter type dropdown
        self.transporter_label = tk.Label(self.input_frame, text="Type of Transporter")
        self.transporter_label.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        self.transporter = tk.StringVar()
        self.transporter_dropdown = ttk.Combobox(self.input_frame, textvariable=self.transporter)
        self.transporter_dropdown.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        # Number of axles dropdown
        self.axles_label = tk.Label(self.input_frame, text="Number of Axles")
        self.axles_label.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        self.axles = tk.IntVar()
        self.axles_dropdown = ttk.Combobox(self.input_frame, textvariable=self.axles)
        self.axles_dropdown['values'] = list(range(1, 101, 1))  # Assuming up to 30 axles
        self.axles_dropdown.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        # Number of files dropdown
        self.files_label = tk.Label(self.input_frame, text="Number of Files")
        self.files_label.grid(row=3, column=0, padx=10, pady=10, sticky="ew")
        self.files = tk.IntVar()
        self.files_dropdown = ttk.Combobox(self.input_frame, textvariable=self.files)
        self.files_dropdown['values'] = (2, 3, 4)
        self.files_dropdown.grid(row=3, column=1, padx=10, pady=10, sticky="ew")
        self.files_dropdown.bind("<<ComboboxSelected>>", self.update_transporter_options)

        # Total weight entry
        self.weight_label = tk.Label(self.input_frame, text="Weight of Cargo (tonnes)")
        self.weight_label.grid(row=4, column=0, padx=10, pady=10, sticky="ew")
        self.weight = tk.DoubleVar()
        self.weight_entry = tk.Entry(self.input_frame, textvariable=self.weight)
        self.weight_entry.grid(row=4, column=1, padx=10, pady=10, sticky="ew")

        # Combination type entry
        self.combination_label = tk.Label(self.input_frame, text="Combination Type")
        self.combination_label.grid(row=5, column=0, padx=10, pady=10, sticky="ew")
        self.combination = tk.StringVar()
        self.combination_entry = tk.Entry(self.input_frame, textvariable=self.combination, fg="grey", validate="key")
        self.combination_entry.grid(row=5, column=1, padx=10, pady=10, sticky="ew")
        self.placeholder = "no1-no2-no3-..."  # Placeholder text
        self.combination_entry.insert(0, self.placeholder)
        self.combination_entry.bind("<FocusIn>", self.clear_placeholder)
        self.combination_entry.bind("<FocusOut>", self.add_placeholder)
        self.combination_entry.config(validatecommand=(self.register(self.validate_combination), '%P'))
        
        # Spacer checkbox
        self.spacer = tk.BooleanVar()
        self.spacer_checkbox = tk.Checkbutton(self.input_frame, text="Spacer", variable=self.spacer, command=self.toggle_spacer_dropdown)
        self.spacer_checkbox.grid(row=6, column=0, padx=10, pady=10, sticky="ew")

        # Spacer axle dropdown (initially hidden)
        self.spacer_axle_label = tk.Label(self.input_frame, text="Spacer Axle")
        self.spacer_axle = tk.IntVar()
        self.spacer_axle_dropdown = ttk.Combobox(self.input_frame, textvariable=self.spacer_axle)
        self.spacer_axle_dropdown['values'] = list(range(2, 10, 2))  # Assuming up to 30 axles
        self.spacer_axle_label.grid_remove()
        self.spacer_axle_dropdown.grid_remove()

        # Calculate button with fixed size
        self.calculate_button = tk.Button(self.input_frame, text="Calculate", command=self.calculate_ground_pressure, width=20, height=2)
        self.calculate_button.grid(row=8, column=0, columnspan=2, pady=20, sticky="ew")

        # Result label
        self.result_label = tk.Label(self.output_frame, text="Results will be displayed here", anchor="w", justify="left")
        self.result_label.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
    def clear_placeholder(self, event):
        current = self.combination_entry.get()
        if current == self.placeholder:
            self.combination_entry.delete(0, "end")
            self.combination_entry.config(fg='black')

    def add_placeholder(self, event):
        current = self.combination_entry.get()
        if not current:
            self.combination_entry.insert(0, self.placeholder)
            self.combination_entry.config(fg='grey')

    def validate_combination(self, value):
         # Allow empty field (important to handle placeholder)
        if value == "":
            return True

            # Allow placeholder to be re-added without validation
        if value == self.placeholder:
            return True

        # Check each character
        allowed_characters = "0123456789-"
        for char in value:
            if char not in allowed_characters:
                return False

        return True

    def update_transporter_options(self, event):
        manufacturer = self.manufacturer.get()
        if manufacturer == "Scheuerle":
            self.transporter_dropdown['values'] = ("INTERCOMBI", "FLATCOMBI", "EUROCOMBI", "SPMT")
        elif manufacturer == "Goldhofer":
            self.transporter_dropdown['values'] = ("FT SERIES", "THP/SL-S SERIES", "THP/SL-L SERIES", "THP/SL SERIES", "SPMT")
        else:
            self.transporter_dropdown['values'] = ()

    def toggle_spacer_dropdown(self):
        if self.spacer.get():
            self.spacer_axle_label.grid(row=7, column=0, padx=10, pady=10, sticky="ew")
            self.spacer_axle_dropdown.grid(row=7, column=1, padx=10, pady=10, sticky="ew")
        else:
            self.spacer_axle_label.grid_remove()
            self.spacer_axle_dropdown.grid_remove()

    def calculate_ground_pressure(self):
        manufacturer = self.manufacturer.get()
        transporter = self.transporter.get()
        axles = self.axles.get()
        files = self.files.get()
        weight_of_cargo = self.weight.get()
        combination_input = self.combination.get()
        spacer = self.spacer.get()
        spacer_axle = self.spacer_axle.get()   
             
        # Validate combination input
        try:
            combination = list(map(int, combination_input.split('-')))
        except ValueError:
            messagebox.showerror("Error", "Invalid combination type format! Please use numbers separated by dashes (e.g., 2-3-4).")
            return
        
        # Count occurrences of each number
        trailer_counts = Counter(combination)
        
        # Validate combination total
        combination_total = int(files) * sum(combination) / 2
        if combination_total != axles:
            messagebox.showerror("Error", "Combination and number of axles do not match!")
            return
        
        # Validate inputs
        if axles <= 0 or files <= 0 or weight_of_cargo <= 0:
            messagebox.showerror("Error", "Invalid input values! Ensure all values are positive.")
            return
        
        #SCHEURLER nested dictionary Scheuerle
        SCHEUERLE = {
            "INTERCOMBI": {
                "axle_space": 1500, #in mm
                "transporter_weight_perAxle": 3.3, #in tonnes
                "file_width": {2: 3000, 3: 5000, 4: 6300}, #in mm
                "connector_weight_perFile": {3:0.06, 4:0.06}, #in tonnes
                "spacer_weight_perAxle": 2 #in tonnes
                },
            "FLATCOMBI": {
                "axle_space": 1500,
                "transporter_weight_perAxle": 3.3,
                "file_width": {2: 3000, 3: 5000, 4: 6300},
                "connector_weight_perFile": {3:0.06, 4:0.06},
                "spacer_weight_perAxle": 0.06
                },
            "EUROCOMBI": {
                "axle_space": 1500,
                "transporter_weight_perAxle": 3.3,
                "file_width": {2: 2750, 4: 5800},
                "connector_weight_perFile": {3:0.06, 4:0.06},
                "spacer_weight_perAxle": 0.06
                },
            "SPMT": {
                "axle_space": 1400,
                "transporter_weight": {4: 16.1, 6: 23.65},
                "file_width": {2: 2430, 4: 5330},
                "connector_weight_perFile": 0.16,
                "spacer_weight":{6: 10.3},
                "PPU":{"Z150":4, "Z350":7.2}
                }
        }

        #COMETTO nested dictionary
        COMETTO = {
            "MSP": {
                "axle_space": 1500,
                "transporter_weight_perAxle": 3.3,
                "axle_width": {2: 3000, 3: 5000, 4: 6300},
                "connector_weight_perFile": {3:0.06, 4:0.06},
                "spacer_weight_perAxle": 0.06
                },
            "FLATCOMBI": {
                "axle_space": 1500,
                "transporter_weight_perAxle": 3.3,
                "axle_width": {2: 3000, 3: 5000, 4: 6300},
                "connector_weight_perFile": {3:0.06, 4:0.06},
                "spacer_weight_perAxle": 0.06
                },
            "EUROCOMBI": {
                "axle_space": 1500,
                "transporter_weight_perAxle": 3.3,
                "axle_width": {2: 2750, 4: 5800},
                "connector_weight_perFile": {3:0.06, 4:0.06},
                "spacer_weight_perAxle": 0.06
                },
            "SPMT": {
                "axle_space": 1400,
                "transporter_weight": {4: 16.1, 6: 23.65},
                "axle_width": {2: 2430, 4: 5330},
                "connector_weight_perFile": 0.16,
                "spacer_weight":{6: 10.3},
                "PPU_weight":{"220KW":6.4, "390KW":7}
                }
        }
        scheuerle_trailers = {
            "INTERCOMBI":SCHEUERLE["EUROCOMBI"],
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
                    messagebox.showerror("Error", "NO equipment in inventory which satisfies requirements!")
                    return
                connector_weight_perFile = value["connector_weight_perFile"][files]
                spacer_weight_perAxle = value["spacer_weight_perAxle"]
                break
            
        if manufacturer == "Scheuerle" and transporter == "SPMT":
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

        # Display the result in the result_label
        self.result_label.config(text=result_message)

if __name__ == "__main__":
    app = Ground_Pressure_Calculator()
    app.mainloop()