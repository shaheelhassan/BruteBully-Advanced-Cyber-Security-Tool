import json
import os
import time

class SessionManager:
    def __init__(self, session_file="session.json"):
        self.session_file = session_file
        self.state = {
            "target": None,
            "target_type": None, # "hash" or "file"
            "last_attempt": None,
            "start_time": None,
            "status": "idle" # idle, running, paused, finished
        }

    def load_session(self):
        if os.path.exists(self.session_file):
            with open(self.session_file, 'r') as f:
                self.state = json.load(f)
            return True
        return False

    def save_session(self):
        with open(self.session_file, 'w') as f:
            json.dump(self.state, f, indent=4)

    def update_progress(self, current_word):
        self.state["last_attempt"] = current_word
        # periodically save? or just update in memory
    
    def start_new(self, target, target_type):
        self.state = {
            "target": target,
            "target_type": target_type,
            "last_attempt": None,
            "start_time": time.time(),
            "status": "running"
        }
        self.save_session()
