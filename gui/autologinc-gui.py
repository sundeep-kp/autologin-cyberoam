#!/usr/bin/env python3
import os
import subprocess
import tkinter as tk
from tkinter import messagebox

# -------- paths --------
BASE = os.path.expanduser("~/.local/share/autologinc")
STATE_FILE = os.path.join(BASE, "state")
PAUSE_FLAG = os.path.join(BASE, "paused")
CONFIG_FILE = os.path.expanduser("~/.cyberoam.conf")
DAEMON = os.path.join(BASE, "autologin.sh")

# -------- helpers --------
def read_state():
    if not os.path.exists(STATE_FILE):
        return "INITIALIZING"
    return open(STATE_FILE).read().strip()

def is_paused():
    return os.path.exists(PAUSE_FLAG)

# -------- GUI --------
root = tk.Tk()
root.title("AutoLoginC")
root.resizable(False, False)

# status text
status_label = tk.Label(root, text="Initializing…", fg="gray")
status_label.pack(pady=(10, 5))

# credentials
tk.Label(root, text="User ID").pack()
user_entry = tk.Entry(root, width=30)
user_entry.pack()

tk.Label(root, text="Password").pack()
pass_entry = tk.Entry(root, width=30, show="*")
pass_entry.pack()

# pause/resume button
pause_btn = tk.Button(root, text="○", width=4, height=1)
pause_btn.pack(pady=10)

# save button
save_btn = tk.Button(root, text="Save")
save_btn.pack(pady=(0, 10))

# -------- logic --------
def refresh():
    state = read_state()

    if state == "OK":
        status_label.config(text="Service running", fg="green")
        pause_btn.config(text="●", state="normal")
    elif state == "PAUSED":
        status_label.config(text="Service paused", fg="orange")
        pause_btn.config(text="○", state="normal")
    elif state == "NO_CONFIG":
        status_label.config(text="Waiting for credentials", fg="red")
        pause_btn.config(state="disabled")
    elif state == "AUTH_FAILED":
        status_label.config(text="Authentication failed", fg="red")
        pause_btn.config(state="disabled")
    elif state == "BAD_CONFIG":
        status_label.config(text="Invalid configuration", fg="red")
        pause_btn.config(state="disabled")
    elif state == "NET_DOWN":
        status_label.config(text="Network unavailable -- please verify wifi/LAN connection", fg="orange")
        pause_btn.config(state="disabled")

    else:
        status_label.config(text="Initializing…", fg="gray")
        pause_btn.config(state="disabled")

    root.after(1000, refresh)

def toggle_pause():
    state = read_state()

    if state == "PAUSED":
        if os.path.exists(PAUSE_FLAG):
            os.remove(PAUSE_FLAG)
    else:
        open(PAUSE_FLAG, "w").close()

def save_and_restart():
    user = user_entry.get().strip()
    password = pass_entry.get().strip()

    if not user or not password:
        messagebox.showerror("Error", "Both fields are required")
        return

    tmp = CONFIG_FILE + ".tmp"
    with open(tmp, "w") as f:
        f.write(
            f'''PORTAL="https://cyberoam.iiitnr.edu.in:8090/login.xml"
USER="{user}"
PASS="{password}"
'''
        )
    os.replace(tmp, CONFIG_FILE)

    if os.path.exists(PAUSE_FLAG):
        os.remove(PAUSE_FLAG)

    subprocess.run(["pkill", "-f", "autologin.sh"])
    subprocess.Popen(
        ["nohup", DAEMON],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    root.destroy()

# wire buttons
pause_btn.config(command=toggle_pause)
save_btn.config(command=save_and_restart)

# kick off refresh loop
refresh()
root.mainloop()
