import customtkinter as ctk
import threading
from tkinter import filedialog
from engine.generator import WordlistGenerator

class GeneratorPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.title_label = ctk.CTkLabel(self, text="Wordlist Factory", font=("Poppins", 24, "bold"), text_color="#1F6AA5")
        self.title_label.grid(row=0, column=0, columnspan=2, padx=30, pady=(30, 20), sticky="w")

        # --- LEFT COLUMN: CONFIGURATION ---
        self.left_frame = ctk.CTkFrame(self, corner_radius=15, border_width=1, border_color="#E0E0E0", fg_color="#F9F9F9")
        self.left_frame.grid(row=1, column=0, padx=(30, 15), pady=(0, 30), sticky="nsew")
        self.left_frame.grid_columnconfigure(0, weight=1)

        # Mode Switcher (Segmented Button)
        self.mode_var = ctk.StringVar(value="Pattern Mode")
        self.mode_switch = ctk.CTkSegmentedButton(
            self.left_frame, 
            values=["Pattern Mode", "Custom Mode"],
            variable=self.mode_var,
            command=self.on_mode_change,
            font=("Poppins", 13, "bold"),
            selected_color="#1F6AA5",
            selected_hover_color="#144870",
            unselected_color="#E5E5E5",
            unselected_hover_color="#D9D9D9",
            text_color=("gray10", "gray90"),
            height=40
        )
        self.mode_switch.pack(padx=20, pady=20, fill="x")

        # Content Container (Holds dynamic inputs)
        self.content_frame = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.content_frame.pack(padx=20, pady=5, fill="both", expand=True)

        # -- Inputs (Created once, packed dynamically) --
        
        # Pattern Inputs
        self.p_label = ctk.CTkLabel(self.content_frame, text="Pattern String", font=("Poppins", 14, "bold"), text_color="gray40")
        self.p_entry = ctk.CTkEntry(self.content_frame, placeholder_text="?l?l?d?d", font=("Poppins", 14), height=45, border_color="#E0E0E0", fg_color="white")
        self.p_entry.bind("<KeyRelease>", self.update_preview)
        self.p_help = ctk.CTkLabel(self.content_frame, text="?l = a-z    ?u = A-Z    ?d = 0-9    ?s = symbols", font=("Consolas", 12), text_color="gray60")

        # Custom Inputs
        self.c_label = ctk.CTkLabel(self.content_frame, text="Character Set", font=("Poppins", 14, "bold"), text_color="gray40")
        self.c_entry = ctk.CTkEntry(self.content_frame, placeholder_text="e.g. abc123", font=("Poppins", 14), height=45, border_color="#E0E0E0", fg_color="white")
        self.c_entry.bind("<KeyRelease>", self.update_preview)
        
        self.len_container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.min_entry = ctk.CTkEntry(self.len_container, placeholder_text="Min Len", font=("Poppins", 14), height=45, border_color="#E0E0E0", fg_color="white")
        self.min_entry.bind("<KeyRelease>", self.update_preview)
        self.max_entry = ctk.CTkEntry(self.len_container, placeholder_text="Max Len", font=("Poppins", 14), height=45, border_color="#E0E0E0", fg_color="white")
        self.max_entry.bind("<KeyRelease>", self.update_preview)

        # Button Container
        self.btn_container = ctk.CTkFrame(self.left_frame, fg_color="transparent")
        self.btn_container.pack(padx=20, pady=20, fill="x", side="bottom")

        # Generate Button
        self.generate_btn = ctk.CTkButton(
            self.btn_container, 
            text="GENERATE WORDLIST", 
            font=("Poppins", 14, "bold"), 
            height=50, 
            corner_radius=10,
            fg_color="#1F6AA5", 
            hover_color="#144870",
            command=self.generate_and_save
        )
        self.generate_btn.pack(side="left", expand=True, fill="x", padx=(0, 10))

        # Stop Button
        self.stop_btn = ctk.CTkButton(
            self.btn_container, 
            text="STOP", 
            font=("Poppins", 14, "bold"), 
            height=50, 
            corner_radius=10,
            fg_color="#FF474C", 
            hover_color="#CC393D",
            state="disabled",
            command=self.stop_generation
        )
        self.stop_btn.pack(side="right", fill="x", padx=(0, 0))

        # --- RIGHT COLUMN: PREVIEW ---
        self.right_frame = ctk.CTkFrame(self, corner_radius=15, border_width=1, border_color="#E0E0E0", fg_color="#F9F9F9")
        self.right_frame.grid(row=1, column=1, padx=(15, 30), pady=(0, 30), sticky="nsew")
        
        self.preview_title = ctk.CTkLabel(self.right_frame, text="Live Output Preview", font=("Poppins", 16, "bold"), text_color="gray40")
        self.preview_title.pack(padx=20, pady=(20, 10), anchor="w")

        self.preview_box = ctk.CTkTextbox(
            self.right_frame, 
            font=("Consolas", 13), 
            fg_color="#1e1e1e", 
            text_color="#00EE00", # Matrix green
            corner_radius=10
        )
        self.preview_box.pack(padx=20, pady=(0, 20), fill="both", expand=True)

        self.status_label = ctk.CTkLabel(self.right_frame, text="Ready", font=("Poppins", 12), text_color="gray50")
        self.status_label.pack(side="bottom", pady=10)

        # Initialize View
        self.on_mode_change("Pattern Mode")
        self.is_generating = False

    def on_mode_change(self, value):
        # Clear existing packs
        for widget in self.content_frame.winfo_children():
            widget.pack_forget()
        self.len_container.pack_forget() 

        if value == "Pattern Mode":
            self.p_label.pack(pady=(10, 5), anchor="w", fill="x")
            self.p_entry.pack(pady=(0, 10), fill="x", padx=0)
            self.p_help.pack(pady=(10, 0), anchor="w")
        else:
            self.c_label.pack(pady=(10, 5), anchor="w", fill="x")
            self.c_entry.pack(pady=(0, 15), fill="x", padx=0)
            
            self.len_container.pack(fill="x", pady=5)
            self.min_entry.pack(side="left", padx=(0, 10), expand=True, fill="x")
            self.max_entry.pack(side="left", padx=(10, 0), expand=True, fill="x")
        
        self.update_preview()

    def update_preview(self, event=None):
        mode = self.mode_var.get()
        gen = WordlistGenerator()
        preview_text = ""
        
        try:
            if mode == "Pattern Mode":
                pat = self.p_entry.get()
                if pat:
                    count = 0
                    try:
                        for word in gen.generate_by_pattern(pat):
                            preview_text += word + "\n"
                            count += 1
                            if count >= 15: 
                                preview_text += "..."
                                break
                    except Exception as e:
                        preview_text = f"Pattern Error: {e}"
            else:
                chars = self.c_entry.get()
                if chars:
                    try:
                        mn = int(self.min_entry.get()) if self.min_entry.get() else 1
                        mx = int(self.max_entry.get()) if self.max_entry.get() else 1
                        
                        count = 0
                        for word in gen.generate_custom(chars, mn, mx):
                            preview_text += word + "\n"
                            count += 1
                            if count >= 15: 
                                preview_text += "..."
                                break
                    except ValueError:
                        pass # Valid case while typing inputs
                    except Exception as e:
                        preview_text = f"Custom Error: {e}"

        except Exception as e:
            print(f"Preview General Error: {e}")
            preview_text = f"Error: {e}"
            
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", preview_text)

    def stop_generation(self):
        self.is_generating = False
        self.status_label.configure(text="Stopping...", text_color="orange")

    def generate_and_save(self):
        if self.is_generating: return

        file_path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text Files", "*.txt")])
        if not file_path:
            return

        mode = self.mode_var.get()
        gen = WordlistGenerator()
        
        self.is_generating = True
        self.generate_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_label.configure(text="Generating...", text_color="#1F6AA5")
        
        def run_gen():
            try:
                count = 0
                with open(file_path, 'w') as f:
                    if mode == "Pattern Mode":
                        pat = self.p_entry.get()
                        for word in gen.generate_by_pattern(pat):
                            if not self.is_generating: break
                            f.write(word + "\n")
                            count += 1
                    else:
                        chars = self.c_entry.get()
                        try:
                            mn = int(self.min_entry.get())
                            mx = int(self.max_entry.get())
                            for word in gen.generate_custom(chars, mn, mx):
                                if not self.is_generating: break
                                f.write(word + "\n")
                                count += 1
                        except ValueError:
                            self.status_label.configure(text="Invalid Length", text_color="#FF474C")
                            self.is_generating = False
                            return

                if self.is_generating:
                   self.status_label.configure(text=f"Done! Generated {count} words.", text_color="green")
                else:
                   self.status_label.configure(text=f"Stopped. Generated {count} words.", text_color="orange")
            except Exception as e:
                self.status_label.configure(text=f"Error: {str(e)}", text_color="#FF474C")
            finally:
                self.is_generating = False
                self.generate_btn.configure(state="normal")
                self.stop_btn.configure(state="disabled")

        threading.Thread(target=run_gen, daemon=True).start()
