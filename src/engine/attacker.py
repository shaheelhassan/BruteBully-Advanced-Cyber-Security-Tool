import hashlib
import zipfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

class Attacker:
    def __init__(self, session_manager):
        self.session = session_manager
        self._stop_event = threading.Event()
        self.found_secret = None
        self.total_attempts = 0
        self.start_time = 0

    def get_stats(self):
        elapsed = time.time() - self.start_time
        if elapsed <= 0: elapsed = 1
        speed = self.total_attempts / elapsed
        return {
            "attempts": self.total_attempts,
            "speed": int(speed), # attempts per second
            "elapsed": int(elapsed)
        }

    def _reset(self):
        self._stop_event.clear()
        self.found_secret = None
        self.total_attempts = 0
        self.start_time = time.time()

    def crack_hash(self, target_hash, wordlist_generator, algorithm="sha256", threads=4):
        self._reset()
        
        def worker(word):
            if self._stop_event.is_set(): return
            
            try:
                # Optimized hashing
                if algorithm == "md5":
                    h = hashlib.md5(word.encode()).hexdigest()
                elif algorithm == "sha1":
                    h = hashlib.sha1(word.encode()).hexdigest()
                else:
                    h = hashlib.sha256(word.encode()).hexdigest()
                
                if h == target_hash:
                    self.found_secret = word
                    self._stop_event.set()
                
                self.total_attempts += 1
            except Exception:
                pass

        with ThreadPoolExecutor(max_workers=threads) as executor:
            for word in wordlist_generator:
                if self._stop_event.is_set(): break
                executor.submit(worker, word)
        
        return self.found_secret

    def crack_zip(self, zip_path, wordlist_generator, threads=4):
        self._reset()
        
        try:
            zf = zipfile.ZipFile(zip_path)
        except Exception as e:
            return f"Error: {e}"

        def worker(word):
            if self._stop_event.is_set(): return
            
            try:
                zf.extractall(pwd=word.encode())
                self.found_secret = word
                self._stop_event.set()
                self.total_attempts += 1
            except:
                self.total_attempts += 1
                pass

        with ThreadPoolExecutor(max_workers=threads) as executor:
            for word in wordlist_generator:
                if self._stop_event.is_set(): break
                executor.submit(worker, word)
        
        return self.found_secret

    def crack_pdf(self, pdf_path, wordlist_generator, threads=4):
        self._reset()

        if not PdfReader:
            return "Error: pypdf not installed"
            
        try:
            # Check if encrypted first?
            pass 
        except:
            pass

        def worker(word):
            if self._stop_event.is_set(): return
            
            try:
                reader = PdfReader(pdf_path)
                if reader.is_encrypted:
                    # Try to decrypt
                    res = reader.decrypt(word)
                    if res > 0: # 1 or 2 means success
                        self.found_secret = word
                        self._stop_event.set()
                self.total_attempts += 1
            except Exception:
                self.total_attempts += 1
                pass

        with ThreadPoolExecutor(max_workers=threads) as executor:
            for word in wordlist_generator:
                if self._stop_event.is_set(): break
                executor.submit(worker, word)

        return self.found_secret

    def stop(self):
        self._stop_event.set()
