import tkinter as tk
from tkinter import scrolledtext, messagebox
import os
import subprocess
import psutil

# ---------- PATH SETUP ---------- #
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.join(BASE_DIR, "..")
TEST_FILES_DIR = os.path.join(PROJECT_DIR, "test_files")
LOG_FILE = os.path.join(PROJECT_DIR, "logs", "detection.log")
ALERT_FLAG = os.path.join(PROJECT_DIR, "logs", "alert.flag")
# -------------------------------- #


class Dashboard(tk.Tk):
    def __init__(self):

                # Clear any old alert flag on startup
        if os.path.exists(ALERT_FLAG):
            os.remove(ALERT_FLAG)

        super().__init__()

        self.title("Ransomware Detection & Response Dashboard")
        self.geometry("520x440")
        self.resizable(False, False)

        # ---------- STATUS LABEL ---------- #
        self.stats_label = tk.Label(
            self,
            text="Attacks: 0 | Encrypted: 0 | Recovered: 0",
            font=("Arial", 11)
        )
        self.stats_label.pack(pady=10)
        
        self.detection_label = tk.Label(
            self,
            text="Detection Time: N/A",
            font=("Arial", 11)
        )
        self.detection_label.pack(pady=5)

                # ---------- STATUS LABEL ---------- #
        self.status_label = tk.Label(
            self,
            text="Status: IDLE",
            font=("Arial", 14, "bold"),
            fg="blue"
        )
        self.status_label.pack(pady=10)

        # ---------- ENCRYPTED FILE COUNT ---------- #
        self.count_label = tk.Label(
            self,
            text="Encrypted Files: 0",
            font=("Arial", 12)
        )
        self.count_label.pack(pady=10)

        # ---------- BUTTONS ---------- #
        self.start_button = tk.Button(
            self,
            text="Start Detector",
            width=25,
            command=self.start_detector
        )
        self.start_button.pack(pady=8)

        self.recover_button = tk.Button(
            self,
            text="Recover Files",
            width=25,
            command=self.recover_files
        )
        self.recover_button.pack(pady=8)


        self.kill_button = tk.Button(
            self,
            text="Emergency Stop",
            width=25,
            fg="white",
            bg="red",
            command=self.emergency_stop
        )
        self.kill_button.pack(pady=8)

        self.log_button = tk.Button(
            self,
            text="View Logs",
            width=25,
            command=self.view_logs
        )
        self.log_button.pack(pady=8)

        # ---------- START BACKGROUND TASKS ---------- #
        self.update_encrypted_count()
        self.check_for_alert()   # ✅ CALLED LAST
        self.update_statistics()
        self.update_detection_time()

    # ---------- FUNCTIONS ---------- #

    def update_encrypted_count(self):
        if os.path.exists(TEST_FILES_DIR):
            count = len(
                [f for f in os.listdir(TEST_FILES_DIR) if f.endswith(".locked")]
            )
        else:
            count = 0

        self.count_label.config(text=f"Encrypted Files: {count}")
        self.after(2000, self.update_encrypted_count)


    def update_detection_time(self):
        dt = self.calculate_detection_time()
        if dt is not None:
            self.detection_label.config(
                text=f"Detection Time: {dt} seconds"
            )
        self.after(3000, self.update_detection_time)
    def emergency_stop(self):
        killed = 0

        for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
            try:
                name = proc.info.get('name', '')
                cmdline = proc.info.get('cmdline') or []
                cmd = " ".join(cmdline)

                # Match python process running ransomware simulator
                if ("python" in name.lower() or "python3" in name.lower()) and \
                   "ransomware_simulator.py" in cmd:
                    proc.kill()
                    killed += 1

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        self.status_label.config(
            text="Status: EMERGENCY STOP",
            fg="red"
        )

        messagebox.showwarning(
            "Emergency Stop",
            f"Emergency stop executed.\nProcesses terminated: {killed}"
        )

    def start_detector(self):
        self.status_label.config(
            text="Status: MONITORING",
            fg="green"
        )

        subprocess.Popen(
            ["python", "detector/detector.py"],
            cwd=PROJECT_DIR
        )
    def update_statistics(self):
        stats = self.calculate_statistics()
        self.stats_label.config(
            text=f"Attacks: {stats['attacks']} | "
                 f"Encrypted: {stats['encrypted']} | "
                 f"Recovered: {stats['recovered']}"
        )
        self.after(3000, self.update_statistics)

    def recover_files(self):
        self.status_label.config(
            text="Status: RECOVERING",
            fg="orange"
        )

        subprocess.Popen(
            ["python", "recovery/decrypt_files.py"],
            cwd=PROJECT_DIR
        )

        self.after(
            3000,
            lambda: self.status_label.config(
                text="Status: IDLE",
                fg="blue"
            )
        )
    def calculate_statistics(self):
        stats = {
            "attacks": 0,
            "encrypted": 0,
            "recovered": 0
        }

        if not os.path.exists(LOG_FILE):
            return stats

        with open(LOG_FILE, "r") as log:
            for line in log:
                if "[ALERT]" in line:
                    stats["attacks"] += 1
                elif "[INFO]" in line:
                    stats["encrypted"] += 1
                elif "[RECOVERY]" in line:
                    stats["recovered"] += 1

        return stats
    
    def view_logs(self):
        log_window = tk.Toplevel(self)
        log_window.title("Detection Logs")
        log_window.geometry("650x420")

        log_text = scrolledtext.ScrolledText(
            log_window,
            wrap=tk.WORD,
            font=("Courier", 10)
        )
        log_text.pack(expand=True, fill="both")

        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r") as f:
                log_text.insert(tk.END, f.read())
        else:
            log_text.insert(tk.END, "No logs found.")

        log_text.config(state=tk.DISABLED)
    def calculate_detection_time(self):
        attack_time = None
        detection_time = None

        if not os.path.exists(LOG_FILE):
            return None

        with open(LOG_FILE, "r") as log:
            for line in log:
                if "[ATTACK_START]" in line:
                    attack_time = float(line.split()[-1])
                elif "[DETECTION_TIME]" in line:
                    detection_time = float(line.split()[-1])

        if attack_time and detection_time:
            return round(detection_time - attack_time, 2)

        return None

    def check_for_alert(self):
        if os.path.exists(ALERT_FLAG):
            messagebox.showwarning(
                "RANSOMWARE ALERT",
                "Ransomware activity detected!\nMalicious process terminated."
            )

            self.status_label.config(
                text="Status: ATTACK BLOCKED",
                fg="red"
            )

            os.remove(ALERT_FLAG)

        self.after(2000, self.check_for_alert)


# ---------- RUN GUI ---------- #
if __name__ == "__main__":
    app = Dashboard()
    app.mainloop()
