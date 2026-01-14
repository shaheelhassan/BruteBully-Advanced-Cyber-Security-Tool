import customtkinter as ctk
from utils.hardware import SystemSpecs

class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="white")
        
        self.welcome_label = ctk.CTkLabel(self, text="System Overview", font=("Poppins", 26, "bold"), text_color="black")
        self.welcome_label.pack(pady=20, padx=20, anchor="w")

        specs = SystemSpecs.get_specs()
        
        # Grid for KPI Boxes
        self.kpi_container = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_container.pack(pady=10, padx=20, fill="x")
        self.kpi_container.grid_columnconfigure((0, 1, 2), weight=1)
        
        # Helper to create box
        def create_kpi_box(parent, title, value, col, row=0, color="#1F6AA5"):
            frame = ctk.CTkFrame(parent, corner_radius=15, border_width=2, border_color=color, fg_color=("white", "gray20"))
            frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            ctk.CTkLabel(frame, text=title, font=("Poppins", 14), text_color="gray50").pack(pady=(15, 5), padx=20, anchor="w")
            ctk.CTkLabel(frame, text=value, font=("Poppins", 20, "bold"), text_color=color).pack(pady=(0, 20), padx=20, anchor="w")
            return frame

        # Blue Row
        create_kpi_box(self.kpi_container, "CPU Model", specs['cpu'], 0, color="#1F6AA5")
        create_kpi_box(self.kpi_container, "Logical Cores", str(specs['cpu_cores']), 1, color="#1F6AA5")
        create_kpi_box(self.kpi_container, "Total RAM", specs['ram_total'], 2, color="#1F6AA5")
        
        # Red Row
        create_kpi_box(self.kpi_container, "Operating System", specs['os'], 0, row=1, color="#FF474C")
        create_kpi_box(self.kpi_container, "GPU Acceleration", specs['gpu'] if specs['gpu'] else "None", 1, row=1, color="#FF474C")
        create_kpi_box(self.kpi_container, "Rec. Threads", str(SystemSpecs.recommend_threads()), 2, row=1, color="#FF474C")


        # Session Status Box
        self.status_frame = ctk.CTkFrame(self, corner_radius=15, border_width=2, border_color="#1F6AA5", fg_color=("white", "gray20"))
        self.status_frame.pack(pady=20, padx=30, fill="x")
        
        self.status_title = ctk.CTkLabel(self.status_frame, text="Active Session", font=("Poppins", 18, "bold"))
        self.status_title.pack(pady=(20,5), padx=20, anchor="w")

        self.status_label = ctk.CTkLabel(self.status_frame, text="No Active Session Logged.", font=("Poppins", 14))
        self.status_label.pack(pady=(0,20), padx=20, anchor="w")
