import tkinter as tk
from tkinter import messagebox

class ReducedPowerCalculator:
    def __init__(self, parent):
        self.parent = parent
        self.start_power_entry = None
        self.db_reduction_entry = None
        self.target_power_label = None
        self.calculate_button = None
        self.reduced_power_window = None

        self.ui_text = {
            "window_title": {
                False: "Reduced Power Calculator",
                True: "Calculateur de puissance reduite",
            },
            "starting_power": {
                False: "Starting Power (Watts):",
                True: "Puissance de depart (watts) :",
            },
            "db_reduction": {
                False: "dB Reduction:",
                True: "Reduction en dB :",
            },
            "target_power": {
                False: "Target Power: {value:.2f} Watts",
                True: "Puissance cible : {value:.2f} watts",
            },
            "target_power_default": {
                False: "Target Power: 0 Watts",
                True: "Puissance cible : 0 watts",
            },
            "calculate": {
                False: "Calculate",
                True: "Calculer",
            },
            "input_error_title": {
                False: "Input Error",
                True: "Erreur de saisie",
            },
            "valid_numbers": {
                False: "Please enter valid numbers for both fields.",
                True: "Veuillez entrer des nombres valides dans les deux champs.",
            },
        }

    def open_reduced_power_calculator(self):

        self.reduced_power_window = tk.Toplevel(self.parent.root)
        self.reduced_power_window.title(self.t("window_title"))
        self.reduced_power_window.geometry("300x150")
        self.reduced_power_window.transient(self.parent.root)
        self.reduced_power_window.lift()  # Bring the window to the front
        self.reduced_power_window.focus_force()  # Focus on the new window
        self.reduced_power_window.bind("<Return>", lambda event: self.calculate_button.invoke())  # Bind Enter key to calculate
        self.reduced_power_window.bind("<Escape>", lambda event: self.reduced_power_window.destroy())  # Bind Escape key to close the window

        self.start_power_entry = tk.Entry(self.reduced_power_window)
        self.start_power_entry.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(self.reduced_power_window, text=self.t("starting_power")).grid(row=0, column=0, padx=5, pady=5)
        self.db_reduction_entry = tk.Entry(self.reduced_power_window)
        self.db_reduction_entry.grid(row=1, column=1, padx=5, pady=5)
        tk.Label(self.reduced_power_window, text=self.t("db_reduction")).grid(row=1, column=0, padx=5, pady=5)

        self.target_power_label = tk.Label(self.reduced_power_window, text=self.t("target_power_default"))
        self.target_power_label.grid(row=3, columnspan=2, pady=5)

        self.calculate_button = tk.Button(self.reduced_power_window, text=self.t("calculate"), command=self.calculate_reduced_power)
        self.calculate_button.grid(row=2, columnspan=2, pady=10)

    def t(self, key, **kwargs):
        text = self.ui_text[key][self.parent.french_mode]
        if kwargs:
            return text.format(**kwargs)
        return text

    def calculate_reduced_power(self):
        """Calculates the target power needed after a specific dB reduction."""
        try:
            # Ratio = 10^(dB / 10)
            start_power_watts = float(self.start_power_entry.get())
            db_reduction = float(self.db_reduction_entry.get())
            power_ratio = 10 ** (db_reduction / 10)

            target_power = start_power_watts / power_ratio
            self.target_power_label.config(text=self.t("target_power", value=target_power))
        except ValueError:
            messagebox.showerror(self.t("input_error_title"), self.t("valid_numbers"))
