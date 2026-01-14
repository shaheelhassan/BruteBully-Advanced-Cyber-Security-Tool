import customtkinter as ctk
import tkinter
from PIL import Image
import threading
import time
from utils.hardware import SystemSpecs

from gui.pages.dashboard import DashboardPage
from gui.pages.generator_page import GeneratorPage
from gui.pages.attack_page import AttackPage
from engine.session import SessionManager

class BruteBullyApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("cl")
        self.geometry("1100x700")
        
        # Default Full Screen / Maximized
        self.after(0, lambda: self.state('zoomed'))
        
        # Remove/Hide Icon
        try:
            self.iconbitmap("assets/icon.ico")
        except Exception:
            pass

        self.session_manager = SessionManager()
        self.session_manager.load_session()
        
        # Configure grid layout (4x4)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure((2, 3), weight=0)
        self.grid_rowconfigure((0, 1, 2), weight=1)

        self.sidebar_font = ("Poppins", 16)
        self.sidebar_font_bold = ("Poppins", 20, "bold")
        
        self.create_sidebar()
        
        # Main content area
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="white")
        self.main_container.grid(row=0, column=1, rowspan=4, sticky="nsew", padx=0, pady=0)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Initialize Pages
        self.pages = {}
        
        self.pages["Dashboard"] = DashboardPage(self.main_container)
        self.pages["Generator"] = GeneratorPage(self.main_container)
        self.pages["Attack"] = AttackPage(self.main_container, self.session_manager)

        self.show_page("Dashboard")

    def create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=250, corner_radius=0, fg_color="#F5F5F7")
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="BruteBully", font=self.sidebar_font_bold)
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Load Icons
        try:
            icon_dashboard = ctk.CTkImage(Image.open("assets/dashboard.png"), size=(24, 24))
            icon_wallet = ctk.CTkImage(Image.open("assets/wallet gen.png"), size=(24, 24))
            icon_attack = ctk.CTkImage(Image.open("assets/attack gen.png"), size=(24, 24))
        except Exception as e:
            print(f"Icon error: {e}")
            icon_dashboard = None
            icon_wallet = None
            icon_attack = None

        btn_color = "transparent"
        btn_hover = ("gray70", "gray30")
        text_col = ("gray10", "gray90")

        self.sidebar_button_1 = ctk.CTkButton(self.sidebar_frame, text="Dashboard", command=lambda: self.show_page("Dashboard"), 
                                              image=icon_dashboard, compound="left",
                                              font=self.sidebar_font, fg_color=btn_color, border_spacing=15, anchor="w", text_color=text_col, hover_color=btn_hover)
        self.sidebar_button_1.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.sidebar_button_2 = ctk.CTkButton(self.sidebar_frame, text="Wordlist Gen", command=lambda: self.show_page("Generator"), 
                                              image=icon_wallet, compound="left",
                                              font=self.sidebar_font, fg_color=btn_color, border_spacing=15, anchor="w", text_color=text_col, hover_color=btn_hover)
        self.sidebar_button_2.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        self.sidebar_button_3 = ctk.CTkButton(self.sidebar_frame, text="Attack Engine", command=lambda: self.show_page("Attack"), 
                                              image=icon_attack, compound="left",
                                              font=self.sidebar_font, fg_color=btn_color, border_spacing=15, anchor="w", text_color=text_col, hover_color=btn_hover)
        self.sidebar_button_3.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Appearance Mode:", anchor="w", 
                                                  font=("Poppins", 12), text_color="gray50")
        self.appearance_mode_label.grid(row=5, column=0, padx=20, pady=(10, 0))
        
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(self.sidebar_frame, values=["Light", "Dark", "System"],
                                                               command=self.change_appearance_mode_event,
                                                               fg_color="#FF474C", button_color="#FF474C", button_hover_color="#CC393D",
                                                               width=210, height=40, font=("Poppins", 14, "bold"), dropdown_font=("Poppins", 12))
        self.appearance_mode_optionemenu.grid(row=6, column=0, padx=20, pady=(5, 20))
        self.appearance_mode_optionemenu.set("Light")

        # Footer
        try:
            icon_heart = ctk.CTkImage(Image.open("assets/heart.png"), size=(12, 12))
            self.footer_label = ctk.CTkLabel(self.sidebar_frame, text="Developed by Shaheel Hassan\nMade with ", 
                                             image=icon_heart, compound="right",
                                             font=("Poppins", 10), text_color="gray50")
        except:
            self.footer_label = ctk.CTkLabel(self.sidebar_frame, text="Developed by Shaheel Hassan\nMade with <3", 
                                             font=("Poppins", 10), text_color="gray50")
        
        self.footer_label.grid(row=7, column=0, padx=20, pady=(0, 20))

    def show_page(self, page_name):
        # Hide all pages
        for page in self.pages.values():
            page.grid_forget()
        
        # Show selected page
        self.pages[page_name].grid(row=0, column=0, sticky="nsew")

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

    def mainloop(self):
        super().mainloop()
