import platform
import psutil
import requests
import time
import socket
import threading
import tkinter as tk
from tkinter import ttk, messagebox

API_URL = "https://ping-hook-app.vercel.app/api/data"

def get_size(bytes, suffix="B"):
    """
    Scale bytes to its proper format
    e.g:
        1253656 => '1.20MB'
        1253656678 => '1.17GB'
    """
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f}{unit}{suffix}"
        bytes /= factor

class PingHookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PingHook Client")
        self.root.geometry("500x600")
        self.root.resizable(False, False)

        # Style
        self.style = ttk.Style()
        self.style.configure("TLabel", font=("Helvetica", 10))
        self.style.configure("TButton", font=("Helvetica", 10))
        self.style.configure("Header.TLabel", font=("Helvetica", 14, "bold"))

        # Main Frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="PingHook System Monitor", style="Header.TLabel")
        title_label.pack(pady=(0, 20))

        # Info Display Area
        self.info_text = tk.Text(main_frame, height=20, width=50, state='disabled', font=("Consolas", 10))
        self.info_text.pack(pady=(0, 20))

        # Buttons Frame
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X)

        self.refresh_btn = ttk.Button(btn_frame, text="Refresh Data", command=self.refresh_data)
        self.refresh_btn.pack(side=tk.LEFT, padx=(0, 10), expand=True, fill=tk.X)

        self.send_btn = ttk.Button(btn_frame, text="Send to API", command=self.send_data)
        self.send_btn.pack(side=tk.LEFT, padx=(10, 0), expand=True, fill=tk.X)

        # Status Bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

        # Data storage
        self.current_data = {}
        
        # Initial load
        self.refresh_data()

    def get_system_info(self):
        uname = platform.uname()
        cpufreq = psutil.cpu_freq()
        svmem = psutil.virtual_memory()
        
        info = {
            "system": uname.system,
            "node_name": uname.node,
            "release": uname.release,
            "version": uname.version,
            "machine": uname.machine,
            "processor": uname.processor,
            "cpu_count_physical": psutil.cpu_count(logical=False),
            "cpu_count_logical": psutil.cpu_count(logical=True),
            "cpu_freq_current": f"{cpufreq.current:.2f}Mhz" if cpufreq else "N/A",
            "cpu_usage_percent": f"{psutil.cpu_percent()}%",
            "ram_total": get_size(svmem.total),
            "ram_available": get_size(svmem.available),
            "ram_used": get_size(svmem.used),
            "ram_percent": f"{svmem.percent}%",
            "ip_address": socket.gethostbyname(socket.gethostname())
        }
        return info

    def get_latency(self, host='google.com'):
        try:
            start = time.time()
            requests.get(f'http://{host}', timeout=3)
            end = time.time()
            return round((end - start) * 1000, 2) # ms
        except:
            return -1

    def refresh_data(self):
        self.status_var.set("Gathering data...")
        self.root.update_idletasks()
        
        # Run in thread to not freeze GUI
        threading.Thread(target=self._gather_data_thread, daemon=True).start()

    def _gather_data_thread(self):
        data = self.get_system_info()
        latency = self.get_latency()
        data['latency_ms'] = latency
        
        self.current_data = data
        
        # Update UI in main thread
        self.root.after(0, self._update_display)

    def _update_display(self):
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)
        
        for key, value in self.current_data.items():
            self.info_text.insert(tk.END, f"{key}: {value}\n")
            
        self.info_text.config(state='disabled')
        self.status_var.set("Data updated.")

    def send_data(self):
        if not self.current_data:
            messagebox.showwarning("Warning", "No data to send. Please refresh first.")
            return
            
        self.status_var.set(f"Sending data to {API_URL}...")
        self.send_btn.config(state='disabled')
        
        threading.Thread(target=self._send_data_thread, daemon=True).start()

    def _send_data_thread(self):
        try:
            response = requests.post(API_URL, json=self.current_data)
            if response.status_code == 200:
                msg = "Success! Data sent."
                self.root.after(0, lambda: messagebox.showinfo("Success", "Data sent successfully!"))
            else:
                msg = f"Failed. Status: {response.status_code}"
                self.root.after(0, lambda: messagebox.showerror("Error", f"Failed to send data.\nStatus: {response.status_code}\nResponse: {response.text}"))
        except Exception as e:
            msg = f"Error: {str(e)}"
            self.root.after(0, lambda: messagebox.showerror("Error", f"Connection error: {e}"))
            
        self.root.after(0, lambda: self.status_var.set(msg))
        self.root.after(0, lambda: self.send_btn.config(state='normal'))

if __name__ == "__main__":
    root = tk.Tk()
    app = PingHookApp(root)
    root.mainloop()
