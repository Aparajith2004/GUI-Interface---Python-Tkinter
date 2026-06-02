import tkinter as tk
from tkinter import messagebox
import json
import os

# -------------------------
# FILE NAME FOR USER DATA
# -------------------------
USER_FILE = "users.json"

# Create file if not exists
if not os.path.exists(USER_FILE):
    with open(USER_FILE, "w") as f:
        json.dump({}, f)

# Load users from file
def load_users():
    with open(USER_FILE, "r") as f:
        return json.load(f)

# Save users to file
def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

# -------------------------
# LOGIN ATTEMPTS
# -------------------------
attempts = 0

# -------------------------
# LOGIN FUNCTION
# -------------------------
def login():
    global attempts
    username = username_entry.get()
    password = password_entry.get()

    users = load_users()

    # Check username and password
    if username in users:
        if users[username]["password"] == password:
            messagebox.showinfo("Success", "LOGIN SUCCESSFUL")
            root.destroy()
            open_welcome_window(username)
        else:
            attempts += 1
            handle_wrong_attempt()
    else:
        attempts += 1
        handle_wrong_attempt()

# -------------------------
# HANDLE WRONG ATTEMPTS
# -------------------------
def handle_wrong_attempt():
    global attempts

    if attempts < 4:
        messagebox.showerror("Error", f"INVALID CREDENTIALS !! Attempt {attempts}/3")
    else:
        messagebox.showerror(
            "SECURITY ALERT",
            "MAY DAY ! MAY DAY !\nSomeone trying to enter the software.\nYou are not allowed.\nCome back later."
        )
        root.destroy()

# -------------------------
# REGISTER WINDOW
# -------------------------
def open_register_window():
    register_window = tk.Toplevel()
    register_window.title("New Registration")
    register_window.geometry("400x450")
    register_window.configure(bg="black")

    tk.Label(register_window, text="Name:", fg="white", bg="black").pack()
    name_entry = tk.Entry(register_window)
    name_entry.pack()

    tk.Label(register_window, text="Age:", fg="white", bg="black").pack()
    age_entry = tk.Entry(register_window)
    age_entry.pack()

    tk.Label(register_window, text="Username:", fg="white", bg="black").pack()
    username_reg = tk.Entry(register_window)
    username_reg.pack()

    tk.Label(register_window, text="Password:", fg="white", bg="black").pack()
    password_reg = tk.Entry(register_window, show="*")
    password_reg.pack()

    tk.Label(register_window, text="Re-enter Password:", fg="white", bg="black").pack()
    re_password_reg = tk.Entry(register_window, show="*")
    re_password_reg.pack()

    def register_user():
        name = name_entry.get()
        age = age_entry.get()
        username = username_reg.get()
        password = password_reg.get()
        re_password = re_password_reg.get()

        if password != re_password:
            messagebox.showerror("Error", "Passwords do not match!")
            return

        users = load_users()

        if username in users:
            messagebox.showerror("Error", "Username already exists!")
            return

        users[username] = {
            "name": name,
            "age": age,
            "password": password
        }

        save_users(users)

        messagebox.showinfo("Success", "Registration Successful!\nNow login.")
        register_window.destroy()

    tk.Button(register_window, text="REGISTER", command=register_user).pack(pady=15)

# -------------------------
# TEMPORARY WELCOME WINDOW
# -------------------------
def open_welcome_window(username):
    welcome = tk.Tk()
    welcome.title("WELCOME")
    welcome.geometry("400x200")
    welcome.configure(bg="black")

    tk.Label(
        welcome,
        text=f"Welcome {username}!",
        fg="white",
        bg="black",
        font=("Arial", 14)
    ).pack(pady=50)

    welcome.mainloop()

# -------------------------
# MAIN LOGIN WINDOW
# -------------------------
root = tk.Tk()
root.title("IIA GUI INTERFACE FREE")
root.geometry("500x400")
root.configure(bg="black")

title_label = tk.Label(
    root,
    text="IIA GUI INTERFACE FREE",
    font=("Arial", 16, "bold"),
    fg="white",
    bg="black"
)
title_label.pack(pady=20)

tk.Label(root, text="Username:", fg="white", bg="black").pack()
username_entry = tk.Entry(root, width=30)
username_entry.pack(pady=5)

tk.Label(root, text="Password:", fg="white", bg="black").pack()
password_entry = tk.Entry(root, show="*", width=30)
password_entry.pack(pady=5)

button_frame = tk.Frame(root, bg="black")
button_frame.pack(pady=20)

login_button = tk.Button(button_frame, text="LOGIN", width=12, command=login)
login_button.grid(row=0, column=0, padx=10)

signup_button = tk.Button(button_frame, text="SIGN IN", width=12, command=open_register_window)
signup_button.grid(row=0, column=1, padx=10)

root.mainloop()
