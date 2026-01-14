import sys
import os

# Add the src directory to the python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

try:
    import customtkinter as ctk
except ImportError:
    print("Installing requirements...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
    import customtkinter as ctk

from gui.app import BruteBullyApp

if __name__ == "__main__":
    ctk.set_appearance_mode("Light")
    ctk.set_default_color_theme("blue") 
    
    app = BruteBullyApp()
    app.mainloop()
