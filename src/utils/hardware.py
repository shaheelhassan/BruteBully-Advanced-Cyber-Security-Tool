import platform
import os
import multiprocessing
try:
    import psutil
except ImportError:
    psutil = None
try:
    import GPUtil
except ImportError:
    GPUtil = None

class SystemSpecs:
    @staticmethod
    def get_specs():
        specs = {
            "os": platform.system() + " " + platform.release(),
            "cpu": platform.processor(),
            "cpu_cores": multiprocessing.cpu_count(),
            "ram_total": "Unknown",
            "gpu": "None Detected"
        }

        if psutil:
            ram = psutil.virtual_memory()
            specs["ram_total"] = f"{round(ram.total / (1024**3), 2)} GB"
        
        if GPUtil:
            gpus = GPUtil.getGPUs()
            if gpus:
                specs["gpu"] = ", ".join([gpu.name for gpu in gpus])
        
        return specs

    @staticmethod
    def recommend_threads():
        cpu_count = multiprocessing.cpu_count()
        # Leave 1-2 cores for system/UI
        return max(1, cpu_count - 1)
