import tkinter as tk
from tkinter import messagebox
import json
import os
import subprocess

# =============================
# SETTINGS
# =============================

PROJECT_PATH = r"C:\IIA_GUI"
FFTW_FLAGS = r"-IC:\fftw -LC:\fftw -lfftw3 -lm"
USER_FILE = "users.json"

# =============================
# USER FILE INIT
# =============================

if not os.path.exists(USER_FILE):
    with open(USER_FILE, "w") as f:
        json.dump({}, f)

def load_users():
    with open(USER_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

attempts = 0

# =============================
# OUTPUT WINDOW
# =============================

def show_output_window(output_text):
    output = tk.Toplevel()
    output.title("OUTPUT WINDOW")
    output.geometry("900x600")
    output.configure(bg="black")

    text_area = tk.Text(output, bg="black", fg="lime")
    text_area.pack(fill="both", expand=True)

    text_area.insert("1.0", output_text)
    text_area.config(state="disabled")

# =============================
# ESP WINDOW
# =============================

def open_esp_window(username):

    esp = tk.Toplevel()
    esp.title("ESP (EASY PROMPT)")
    esp.geometry("900x600")
    esp.configure(bg="black")

    tk.Label(esp,
             text=f"WELCOME {username} TO ESP (EASY PROMPT)",
             fg="white",
             bg="black",
             font=("Arial", 16, "bold")).pack(pady=10)

    tk.Label(esp,
             text="Type: run code1.c   (example)",
             fg="lime",
             bg="black").pack()

    command_box = tk.Text(esp,
                          height=5,
                          bg="black",
                          fg="white",
                          insertbackground="white")
    command_box.pack(fill="x", padx=20, pady=20)

    command_box.insert("1.0", "-> ")

    def execute_command(event=None):
        command = command_box.get("1.0", tk.END).strip()

        if not command.startswith("->"):
            return

        command = command.replace("->", "").strip()

        if not command.startswith("run "):
            messagebox.showerror("Error", "Use format: run filename.c")
            return

        filename = command.replace("run", "").strip()

        file_path = os.path.join(PROJECT_PATH, filename)

        if not os.path.exists(file_path):
            messagebox.showerror("Error", "File not found!")
            return

        try:
            compile_cmd = f"gcc {filename} {FFTW_FLAGS} -o run_temp.exe"

            compile_process = subprocess.run(
                compile_cmd,
                shell=True,
                cwd=PROJECT_PATH,
                capture_output=True,
                text=True
            )

            if compile_process.returncode != 0:
                show_output_window("COMPILATION ERROR:\n\n" + compile_process.stderr)
                return

            run_process = subprocess.run(
                "run_temp.exe",
                shell=True,
                cwd=PROJECT_PATH,
                capture_output=True,
                text=True
            )

            show_output_window(run_process.stdout + run_process.stderr)

        except Exception as e:
            show_output_window(str(e))

    command_box.bind("<Return>", execute_command)

# =============================
# CODE DISPLAY WINDOW
# =============================

def open_code_window(username, filename, title):

    code_window = tk.Toplevel()
    code_window.title(title)
    code_window.geometry("900x600")
    code_window.configure(bg="black")

    tk.Label(code_window, text=title,
             fg="white", bg="black",
             font=("Arial", 14, "bold")).pack(pady=10)

    text_area = tk.Text(code_window, bg="black", fg="lime")
    text_area.pack(fill="both", expand=True)

    file_path = os.path.join(PROJECT_PATH, filename)

    if os.path.exists(file_path):
        with open(file_path, "r") as f:
            text_area.insert("1.0", f.read())
    else:
        text_area.insert("1.0", "FILE NOT FOUND")

    text_area.config(state="disabled")

    tk.Button(code_window,
              text="EXECUTION",
              bg="red",
              fg="white",
              command=lambda: open_esp_window(username)
              ).pack(pady=10)

# =============================
# WELCOME WINDOW
# =============================

def open_welcome_window(username):

    welcome = tk.Toplevel()
    welcome.title("WELCOME TO IIA GUI")
    welcome.geometry("700x600")
    welcome.configure(bg="black")

    tk.Label(welcome,
             text="IIA GUI INTERFACE FREE LICENSE SOFTWARE",
             font=("Arial", 18, "bold"),
             fg="white",
             bg="black").pack(pady=20)

    tk.Label(welcome,
             text="Welcome to IIA GUI INTERFACE SOFTWARE, this is used only for the students Project works,\n"
                  "other studies work, as this is a free software, students can use them to execute\n"
                  "the codes in a single command and also lean the code lines for free",
             fg="lime",
             bg="black",
             justify="center").pack(pady=20)

    tk.Button(welcome, text="Code 1",
              width=20,
              command=lambda: open_code_window(username, "code1.c", "CODE 1")).pack(pady=5)

    tk.Button(welcome, text="Code 2",
              width=20,
              command=lambda: open_code_window(username, "code2.c", "CODE 2")).pack(pady=5)

    tk.Button(welcome, text="Code 3",
              width=20,
              command=lambda: open_code_window(username, "code3.c", "CODE 3")).pack(pady=5)

    tk.Button(welcome, text="Code 4",
              width=20,
              command=lambda: open_code_window(username, "code4.c", "CODE 4")).pack(pady=5)

# =============================
# LOGIN FUNCTION
# =============================

def login():
    global attempts
    username = username_entry.get()
    password = password_entry.get()

    users = load_users()

    if username in users and users[username]["password"] == password:
        messagebox.showinfo("Success", "LOGIN SUCCESSFUL")
        root.withdraw()
        open_welcome_window(username)
    else:
        attempts += 1
        if attempts < 4:
            messagebox.showerror("Error", f"INVALID CREDENTIALS !! Attempt {attempts}/3")
        else:
            messagebox.showerror("SECURITY ALERT", "Access Denied.")
            root.destroy()

# =============================
# REGISTER WINDOW
# =============================

def open_register_window():
    register = tk.Toplevel()
    register.title("Registration")
    register.geometry("300x250")
    register.configure(bg="black")

    tk.Label(register, text="Username:", fg="white", bg="black").pack()
    user_entry = tk.Entry(register)
    user_entry.pack()

    tk.Label(register, text="Password:", fg="white", bg="black").pack()
    pass_entry = tk.Entry(register, show="*")
    pass_entry.pack()

    def register_user():
        username = user_entry.get()
        password = pass_entry.get()

        users = load_users()

        if username in users:
            messagebox.showerror("Error", "User exists!")
            return

        users[username] = {"password": password}
        save_users(users)

        messagebox.showinfo("Success", "Registered Successfully")
        register.destroy()

    tk.Button(register, text="REGISTER", command=register_user).pack(pady=10)

# =============================
# MAIN WINDOW
# =============================

root = tk.Tk()
root.title("IIA GUI INTERFACE FREE")
root.geometry("500x400")
root.configure(bg="black")

tk.Label(root,
         text="IIA GUI INTERFACE FREE LICENSE SOFTWARE",
         font=("Arial", 16, "bold"),
         fg="white",
         bg="black").pack(pady=20)

tk.Label(root, text="Username:", fg="white", bg="black").pack()
username_entry = tk.Entry(root)
username_entry.pack()

tk.Label(root, text="Password:", fg="white", bg="black").pack()
password_entry = tk.Entry(root, show="*")
password_entry.pack()

tk.Button(root, text="LOGIN", command=login).pack(pady=10)
tk.Button(root, text="SIGN IN", command=open_register_window).pack()

root.mainloop()
