import tkinter as tk
from tkinter import messagebox
import json
import os

# -------------------------
# USER FILE
# -------------------------
USER_FILE = "users.json"

if not os.path.exists(USER_FILE):
    with open(USER_FILE, "w") as f:
        json.dump({}, f)

def load_users():
    with open(USER_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

# -------------------------
# LOGIN ATTEMPTS
# -------------------------
attempts = 0

# -------------------------
# CODES (SHORT VERSION FOR NOW)
# -------------------------

CODE_1 = """
// Full_FFT_SHIFT_+_2D_FFT_SHIFT_+_FULL_FFT_SHIFT
#include <stdio.h>
int main(){
    printf("Running CODE 1...\\n");
    return 0;
}
"""

CODE_2 = """
// FFT_2D_SHIFT
#include <stdio.h>
int main(){
    printf("Running CODE 2...\\n");
    return 0;
}
"""

CODE_3 = """
// SHIFT_ARRAY_FFT
#include <stdio.h>
int main(){
    printf("Running CODE 3...\\n");
    return 0;
}
"""

CODE_4 = """
// TEST_FFT_SHIFT
#include <stdio.h>
int main(){
    printf("Running CODE 4...\\n");
    return 0;
}
"""

# -------------------------
# LOGIN FUNCTION
# -------------------------
def login():
    global attempts
    username = username_entry.get()
    password = password_entry.get()

    users = load_users()

    if username in users and users[username]["password"] == password:
        messagebox.showinfo("Success", "LOGIN SUCCESSFUL")
        root.destroy()
        open_welcome_window(username)
    else:
        attempts += 1
        if attempts < 4:
            messagebox.showerror("Error", f"INVALID CREDENTIALS !! Attempt {attempts}/3")
        else:
            messagebox.showerror(
                "SECURITY ALERT",
                "MAY DAY ! MAY DAY !\nSomeone trying to enter.\nCome back later."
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
# CODE DISPLAY WINDOW
# -------------------------
def open_code_window(username, code_text, title):

    code_window = tk.Toplevel()
    code_window.title(title)
    code_window.geometry("800x600")
    code_window.configure(bg="black")

    tk.Label(code_window, text=title,
             fg="white", bg="black",
             font=("Arial", 14, "bold")).pack(pady=10)

    text_area = tk.Text(code_window,
                        bg="black",
                        fg="lime",
                        insertbackground="white")
    text_area.pack(fill="both", expand=True, padx=10, pady=10)

    text_area.insert("1.0", code_text)
    text_area.config(state="disabled")

    tk.Button(code_window,
              text="EXECUTE THE CODE ??",
              bg="red",
              fg="white",
              font=("Arial", 12, "bold"),
              command=lambda: open_esp_window(username)
              ).pack(pady=10)

# -------------------------
# ESP WINDOW
# -------------------------
def open_esp_window(username):

    esp = tk.Toplevel()
    esp.title("ESP (EASY PROMPT)")
    esp.geometry("700x400")
    esp.configure(bg="black")

    text_area = tk.Text(esp,
                        bg="black",
                        fg="white",
                        insertbackground="white")
    text_area.pack(fill="both", expand=True)

    text_area.insert("1.0",
                     f"Welcome {username} to ESP (EASY PROMPT)\n\n-> ")

# -------------------------
# WELCOME WINDOW
# -------------------------
def open_welcome_window(username):
    welcome = tk.Tk()
    welcome.title("WELCOME TO IIA, BANGALORE !!")
    welcome.geometry("700x500")
    welcome.configure(bg="black")

    tk.Label(welcome,
             text="WELCOME TO IIA, BANGALORE !!",
             font=("Arial", 18, "bold"),
             fg="white",
             bg="black").pack(pady=15)

    tk.Label(welcome,
             text="This is a free GUI INTERFACE SOFTWARE\n"
                  "for students project usage.\n"
                  "Happy Journey !!",
             fg="white",
             bg="black").pack(pady=10)

    codes_frame = tk.Frame(welcome, bg="black")
    codes_frame.pack(anchor="w", padx=30)

    tk.Label(codes_frame, text="1. Code 1", fg="white", bg="black").pack(anchor="w")
    tk.Label(codes_frame, text="2. Code 2", fg="white", bg="black").pack(anchor="w")
    tk.Label(codes_frame, text="3. Code 3", fg="white", bg="black").pack(anchor="w")
    tk.Label(codes_frame, text="4. Code 4", fg="white", bg="black").pack(anchor="w")

    tk.Label(welcome,
             text="\nSELECT ANY 4 PROGRAMS",
             fg="white",
             bg="black",
             font=("Arial", 14, "bold")).pack(pady=15)

    button_frame = tk.Frame(welcome, bg="black")
    button_frame.pack()

    tk.Button(button_frame, text="Button 1 (Code 1)", width=20,
              command=lambda: open_code_window(username, CODE_1,
              "Full_FFT_SHIFT")).pack(pady=5)

    tk.Button(button_frame, text="Button 2 (Code 2)", width=20,
              command=lambda: open_code_window(username, CODE_2,
              "FFT_2D_SHIFT")).pack(pady=5)

    tk.Button(button_frame, text="Button 3 (Code 3)", width=20,
              command=lambda: open_code_window(username, CODE_3,
              "SHIFT_ARRAY_FFT")).pack(pady=5)

    tk.Button(button_frame, text="Button 4 (Code 4)", width=20,
              command=lambda: open_code_window(username, CODE_4,
              "TEST_FFT_SHIFT")).pack(pady=5)

    welcome.mainloop()

# -------------------------
# MAIN LOGIN WINDOW
# -------------------------
root = tk.Tk()
root.title("IIA GUI INTERFACE FREE")
root.geometry("500x400")
root.configure(bg="black")

tk.Label(root,
         text="IIA GUI INTERFACE FREE",
         font=("Arial", 16, "bold"),
         fg="white",
         bg="black").pack(pady=20)

tk.Label(root, text="Username:", fg="white", bg="black").pack()
username_entry = tk.Entry(root, width=30)
username_entry.pack(pady=5)

tk.Label(root, text="Password:", fg="white", bg="black").pack()
password_entry = tk.Entry(root, show="*", width=30)
password_entry.pack(pady=5)

button_frame = tk.Frame(root, bg="black")
button_frame.pack(pady=20)

tk.Button(button_frame, text="LOGIN", width=12,
          command=login).grid(row=0, column=0, padx=10)

tk.Button(button_frame, text="SIGN IN", width=12,
          command=open_register_window).grid(row=0, column=1, padx=10)

root.mainloop()
