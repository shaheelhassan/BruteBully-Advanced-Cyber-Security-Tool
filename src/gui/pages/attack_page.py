import customtkinter as ctk
import threading
import time
from tkinter import filedialog
from engine.attacker import Attacker
from engine.session import SessionManager
from engine.generator import WordlistGenerator

class AttackPage(ctk.CTkFrame):
    def __init__(self, parent, session_manager: SessionManager):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        
        self.session_manager = session_manager
        self.attacker = Attacker(self.session_manager)
        self.is_running = False
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2) # log area slightly wider
        self.grid_rowconfigure(1, weight=1)

        self.title_label = ctk.CTkLabel(self, text="Attack Command Center", font=("Poppins", 24, "bold"))
        self.title_label.grid(row=0, column=0, columnspan=2, padx=20, pady=20, sticky="w")

        # LEFT COLUMN - CONFIGURATION
        self.config_frame = ctk.CTkFrame(self, corner_radius=15, border_width=1, border_color="gray80", fg_color=("white", "gray20"))
        self.config_frame.grid(row=1, column=0, padx=(20, 10), pady=10, sticky="nsew")
        
        self.config_title = ctk.CTkLabel(self.config_frame, text="Mission Config", font=("Poppins", 16, "bold"), text_color="gray50")
        self.config_title.pack(pady=15, padx=20, anchor="w")

        # Load Check
        saved_target = self.session_manager.state.get("target", "")
        saved_type = self.session_manager.state.get("target_type", "Hash")
        if saved_type is None: saved_type = "Hash"
        
        # Target Type
        self.type_label = ctk.CTkLabel(self.config_frame, text="Target Type", font=("Poppins", 12, "bold"))
        self.type_label.pack(pady=(10,5), padx=20, anchor="w")
        
        self.type_var = ctk.StringVar(value=saved_type)
        self.type_switch = ctk.CTkSegmentedButton(self.config_frame, values=["Hash", "Zip File", "PDF File"], variable=self.type_var, command=self.on_type_change,
                                                  selected_color="#1F6AA5", selected_hover_color="#144870", font=("Poppins", 12))
        self.type_switch.pack(pady=0, padx=20, fill="x")

        # Target Input
        self.target_label = ctk.CTkLabel(self.config_frame, text="Target Value / Path", font=("Poppins", 12, "bold"))
        self.target_label.pack(pady=(15,5), padx=20, anchor="w")

        self.target_entry = ctk.CTkEntry(self.config_frame, placeholder_text="Enter Hash String", font=("Poppins", 14), height=40)
        self.target_entry.pack(pady=0, padx=20, fill="x")
        
        self.file_btn = ctk.CTkButton(self.config_frame, text="Select Target File", command=self.select_target_file, 
                                      fg_color="#3B8ED0", hover_color="#36719F", font=("Poppins", 12), height=40)
        # Hidden by default

        # Wordlist
        self.wl_label = ctk.CTkLabel(self.config_frame, text="Wordlist Source", font=("Poppins", 12, "bold"))
        self.wl_label.pack(pady=(15,5), padx=20, anchor="w")
        
        self.wordlist_path = ctk.StringVar(value="")
        self.wordlist_btn = ctk.CTkButton(self.config_frame, text="Load Wordlist File...", command=self.select_wordlist, 
                                          fg_color="transparent", border_width=1, border_color="gray60", text_color=("gray10", "gray90"),
                                          hover_color=("gray90", "gray30"), font=("Poppins", 12), height=40)
        self.wordlist_btn.pack(pady=0, padx=20, fill="x")
        
        self.wordlist_label = ctk.CTkLabel(self.config_frame, textvariable=self.wordlist_path, font=("Poppins", 10), text_color="gray60")
        self.wordlist_label.pack(pady=(5, 0))
        
        # Threads
        self.threads_label = ctk.CTkLabel(self.config_frame, text="Threads: 4", font=("Poppins", 12, "bold"))
        self.threads_label.pack(pady=(15, 5), padx=20, anchor="w")
        
        self.threads_slider = ctk.CTkSlider(self.config_frame, from_=1, to=32, number_of_steps=31, command=self.update_threads_label, button_color="#1F6AA5", progress_color="#1F6AA5")
        self.threads_slider.set(4)
        self.threads_slider.pack(pady=5, padx=20, fill="x")


        # RIGHT COLUMN - MONITOR & LOGS
        self.right_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.right_frame.grid(row=1, column=1, padx=(10, 20), pady=10, sticky="nsew")
        self.right_frame.grid_rowconfigure(1, weight=1)
        self.right_frame.grid_columnconfigure((0, 1), weight=1)

        # KPI ROW
        self.kpi_speed = self.create_kpi_card(self.right_frame, "Speed (H/s)", "0", 0, 0, "#1F6AA5")
        self.kpi_attempts = self.create_kpi_card(self.right_frame, "Total Attempts", "0", 1, 0, "#FF474C")

        # LOG BOX
        self.log_frame = ctk.CTkFrame(self.right_frame, corner_radius=15, border_width=1, border_color="gray80", fg_color=("black", "gray10"))
        self.log_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(10, 0))
        
        self.log_label = ctk.CTkLabel(self.log_frame, text="Operation Log", font=("Consolas", 12), text_color="gray50")
        self.log_label.pack(anchor="w", padx=15, pady=5)

        self.output_box = ctk.CTkTextbox(self.log_frame, font=("Consolas", 12), text_color="#00ff00", fg_color="transparent")
        self.output_box.pack(fill="both", expand=True, padx=10, pady=10)

        # ACTION BUTTONS (Bottom Spanning)
        self.controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.controls_frame.grid(row=2, column=0, columnspan=2, padx=20, pady=10, sticky="ew")
        
        self.start_btn = ctk.CTkButton(self.controls_frame, text="ENGAGE ATTACK", fg_color="#1F6AA5", hover_color="#144870", 
                                       text_color="white", command=self.start_attack, font=("Poppins", 14, "bold"), height=50, corner_radius=10)
        self.start_btn.pack(side="left", padx=(0, 10), pady=0, expand=True, fill="x")
        
        self.stop_btn = ctk.CTkButton(self.controls_frame, text="ABORT OPERATION", state="disabled", fg_color="#FF474C", hover_color="#CC393D", 
                                      text_color="white", command=self.stop_attack, font=("Poppins", 14, "bold"), height=50, corner_radius=10)
        self.stop_btn.pack(side="right", padx=(10, 0), pady=0, expand=True, fill="x")
        
        # Apply initial state
        self.on_type_change(saved_type)

    def create_kpi_card(self, parent, title, value, col, row, color):
        frame = ctk.CTkFrame(parent, corner_radius=15, border_width=2, border_color=color, fg_color=("white", "gray20"), height=100)
        frame.grid(row=row, column=col, padx=5, pady=0, sticky="ew")
        frame.pack_propagate(False) # fixed height
        
        ctk.CTkLabel(frame, text=title, font=("Poppins", 12), text_color="gray50").pack(pady=(15, 0), padx=20, anchor="w")
        lbl = ctk.CTkLabel(frame, text=value, font=("Poppins", 24, "bold"), text_color=color)
        lbl.pack(pady=(0, 10), padx=20, anchor="w")
        return lbl

    def on_type_change(self, value):
        if value in ["Zip File", "PDF File"]:
            self.target_entry.pack_forget()
            self.file_btn.pack(pady=0, padx=20, fill="x", after=self.target_label)
        else:
            self.file_btn.pack_forget()
            self.target_entry.pack(pady=0, padx=20, fill="x", after=self.target_label)
            self.target_entry.configure(placeholder_text="Enter Hash String")

    def select_target_file(self):
        f = filedialog.askopenfilename()
        if f:
            self.target_entry.pack(pady=0, padx=20, fill="x", after=self.target_label) # Show entry to store path
            self.target_entry.delete(0, "end")
            self.target_entry.insert(0, f)
            self.file_btn.configure(text=f"Selected: {f.split('/')[-1]}")

    def select_wordlist(self):
        f = filedialog.askopenfilename()
        if f:
            self.wordlist_path.set(f)
            self.wordlist_btn.configure(text=f"Loaded: {f.split('/')[-1]}")

    def update_threads_label(self, value):
        self.threads_label.configure(text=f"Threads: {int(value)}")

    def log(self, msg):
        self.output_box.insert("end", f"[{time.strftime('%H:%M:%S')}] {msg}\n")
        self.output_box.see("end")

    def stop_attack(self):
        self.attacker.stop()
        self.is_running = False
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.log("Attack Stopped by User.")

    def monitor_loop(self):
        if self.is_running:
            stats = self.attacker.get_stats()
            self.kpi_speed.configure(text=f"{stats['speed']}")
            self.kpi_attempts.configure(text=f"{stats['attempts']}")
            self.after(500, self.monitor_loop)

    def start_attack(self):
        if self.is_running: return
        
        target = self.target_entry.get()
        wl_path = self.wordlist_path.get()
        
        if not target or not wl_path:
            self.log("Error: Target and Wordlist are required.")
            return

        self.is_running = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.log(f"Starting attack on {target}...")
        
        threads = int(self.threads_slider.get())
        
        self.monitor_loop()
        
        # Generator from file
        def file_gen():
            with open(wl_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    yield line.strip()
        
        target_type = self.type_var.get()

        def run():
            if target_type == "Hash":
                # Detect Algo (naive)
                algo = "sha256"
                if len(target) == 32: algo = "md5"
                elif len(target) == 40: algo = "sha1"
                
                self.log(f"Detected Algorithm: {algo}")
                res = self.attacker.crack_hash(target, file_gen(), algorithm=algo, threads=threads)
            elif target_type == "Zip File":
                res = self.attacker.crack_zip(target, file_gen(), threads=threads)
            else: # PDF
                res = self.attacker.crack_pdf(target, file_gen(), threads=threads)
            
            self.after(0, lambda: self.finish_attack(res))

        threading.Thread(target=run, daemon=True).start()

    def finish_attack(self, result):
        self.is_running = False
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        if result:
            self.log(f"SUCCESS! Secret Found: {result}")
            ctk.CTkLabel(self.output_box, text=f"FOUND: {result}", font=("Arial", 20, "bold"), text_color="green", bg_color="black").pack(pady=20)
        else:
            self.log("Attack Finished. No match found in wordlist.")
