import tkinter as tk
from tkinter import ttk

class PageJeu(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg="#0b1020")

        label_jeu = tk.Label(
            self,
            text="Page de jeu - en construction",
            bg="#0b1020",
            fg="white",
            font=("Arial", 24)
        )
        label_jeu.pack(pady=20)