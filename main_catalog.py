"""Главное окно приложения с каталогом книг."""

import tkinter as tk
from pathlib import Path
from tkinter import ttk

from PIL import Image, ImageTk

import database as db
from catalog import create_product_card
from config import APP_TITLE, COLOR_HEADER, FONT_FAMILY

LOGO_PATH = Path(__file__).resolve().parent / "resources" / "logo.png"


class CatalogWindow:
    """Окно каталога: шапка и прокручиваемый список карточек."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry("900x700")
        self.logo_photo = None
        self.build_ui()
        self.load_products()

    def build_ui(self):
        header = tk.Frame(self.root, bg=COLOR_HEADER)
        header.pack(fill="x")

        if LOGO_PATH.is_file():
            try:
                logo = Image.open(LOGO_PATH).resize((50, 50))
                self.logo_photo = ImageTk.PhotoImage(logo)
                tk.Label(
                    header, image=self.logo_photo, bg=COLOR_HEADER
                ).pack(side="left", padx=10, pady=10)
            except Exception:
                self.logo_photo = None

        tk.Label(
            header, text="КАТАЛОГ ТОВАРОВ",
            font=(FONT_FAMILY, 16, "bold"), bg=COLOR_HEADER,
        ).pack(pady=15)

        self.canvas = tk.Canvas(self.root, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.catalog_frame = tk.Frame(self.canvas, bg="white")
        self.catalog_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.catalog_frame, anchor="nw"
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind("<Configure>", self._stretch_catalog)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _stretch_catalog(self, event):
        """Карточки тянутся на всю ширину области прокрутки."""
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def load_products(self):
        for product in db.get_all_products():
            create_product_card(self.catalog_frame, product)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    CatalogWindow().run()
