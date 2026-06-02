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
# GLOBAL ERROR TRACKING (STEP 6)
# =============================

last_login_error = ""
last_command = ""
last_validation_error = ""
last_compile_error = ""
last_runtime_error = ""
last_executed_file = ""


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
# INSTANT LINE BY LINE EXPLANATION
# =============================

def generate_instant_explanation(filename):

    file_path = os.path.join(PROJECT_PATH, filename)

    if not os.path.exists(file_path):
        return "\nNo file available for explanation.\n"

    explanation = "\n\n========== LINE BY LINE EXPLANATION ==========\n\n"

    with open(file_path, "r") as f:
        lines = f.readlines()

    for i, line in enumerate(lines, 1):
        code = line.rstrip()

        explanation += f"Line {i}: {code}\n"

        if "#include" in code:
            explanation += "→ Includes required header file for compilation.\n\n"
        elif "int main" in code:
            explanation += "→ Main function. Program execution starts here.\n\n"
        elif "for" in code:
            explanation += "→ Loop used to repeat operations.\n\n"
        elif "while" in code:
            explanation += "→ While loop runs until condition becomes false.\n\n"
        elif "fftw_" in code:
            explanation += "→ FFTW library function performing Fourier Transform.\n\n"
        elif "malloc" in code:
            explanation += "→ Allocates dynamic memory.\n\n"
        elif "free" in code:
            explanation += "→ Frees allocated memory.\n\n"
        elif "return" in code:
            explanation += "→ Ends function and returns value.\n\n"
        else:
            explanation += "→ Performs specific program operation.\n\n"

    explanation += "========== END OF EXPLANATION ==========\n\n"

    return explanation


# =============================
# PROFESSIONAL HELP SYSTEM
# =============================

def open_help_window(parent):

    help_win = tk.Toplevel(parent)
    help_win.title("HELP")
    help_win.geometry("450x550")
    help_win.configure(bg="black")

    tk.Label(help_win,
             text="Detailed Information of the GUI Created",
             fg="white",
             bg="black",
             font=("Arial", 11, "bold")).pack(pady=10)

    tk.Label(help_win,
             text="Welcome,\nCould you please tell me the problem you are facing with please??",
             fg="white",
             bg="black").pack(pady=10)

    problem_box = tk.Text(help_win, height=6,
                          bg="black", fg="white")
    problem_box.pack(fill="x", padx=10)

    result_box = tk.Text(help_win, height=12,
                         bg="black", fg="lime")
    result_box.pack(fill="both", expand=True, padx=10, pady=10)

    def analyze_problem():
        global last_login_error, last_validation_error
        global last_compile_error, last_runtime_error

        solution = ""

        # LOGIN ERRORS
        if last_login_error:
            solution = f"LOGIN ISSUE DETECTED:\n\n{last_login_error}\n\nCheck your username/password."

        # COMMAND VALIDATION
        elif last_validation_error:
            solution = f"COMMAND FORMAT ISSUE:\n\n{last_validation_error}\n\nCorrect format:\nrun filename.c"

        # COMPILATION ERRORS
        elif last_compile_error:
            if "fftw3.h" in last_compile_error:
                solution = ("FFTW header not found.\n\n"
                            "Make sure:\n"
                            "1. fftw3.h exists in C:\\fftw\n"
                            "2. -IC:\\fftw and -LC:\\fftw flags are correct.")
            else:
                solution = f"COMPILATION ERROR:\n\n{last_compile_error}"

        # RUNTIME ERRORS
        elif last_runtime_error:
            if "Cannot open input file" in last_runtime_error:
                solution = ("Runtime input file missing.\n\n"
                            "Ensure required input file exists in C:\\IIA_GUI")
            else:
                solution = f"RUNTIME ERROR:\n\n{last_runtime_error}"

        else:
            solution = ("No technical error detected.\n\n"
                        "If program did not behave as expected,\n"
                        "verify command syntax or input values.")

        result_box.delete("1.0", tk.END)
        result_box.insert("1.0", solution)

    tk.Button(help_win,
              text="ANALYZE",
              bg="green",
              fg="white",
              command=analyze_problem).pack(pady=5)

    tk.Button(help_win,
              text="END CONVERSATION",
              bg="red",
              fg="white",
              command=help_win.destroy).pack(pady=10)

# =============================
# OUTPUT WINDOW
# =============================

def show_output_window(output_text):

    global last_executed_file

    output = tk.Toplevel()
    output.title("OUTPUT WINDOW")
    output.geometry("900x650")
    output.configure(bg="black")

    text_area = tk.Text(output, bg="black", fg="lime")
    text_area.pack(fill="both", expand=True)

    text_area.insert("1.0", output_text)

    # Ask for explanation
    text_area.insert(tk.END,
        "\n\n=========================================\n"
        "IF EXPLANATION IS NEEDED FOR THE CODE\n"
        "Type YES or NO below and press ENTER\n"
        "=========================================\n"
    )

    text_area.config(state="disabled")

    # Entry box for YES / NO
    response_entry = tk.Entry(output, bg="black", fg="white", insertbackground="white")
    response_entry.pack(fill="x", padx=10, pady=10)

    def handle_response(event=None):

        response = response_entry.get().strip().upper()

        if response == "YES":

            if last_executed_file:
                explanation = generate_instant_explanation(last_executed_file)

                explanation_window = tk.Toplevel(output)
                explanation_window.title("CODE EXPLANATION")
                explanation_window.geometry("900x650")
                explanation_window.configure(bg="black")

                exp_text = tk.Text(explanation_window, bg="black", fg="cyan")
                exp_text.pack(fill="both", expand=True)

                exp_text.insert("1.0", explanation)
                exp_text.config(state="disabled")

            else:
                messagebox.showerror("Error", "No executed file found.")

        elif response == "NO":
            output.destroy()

        else:
            messagebox.showerror("Error", "Please type YES or NO")

    response_entry.bind("<Return>", handle_response)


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

    # HELP BUTTON
    tk.Button(esp,
              text="HELP",
              bg="orange",
              command=lambda: open_help_window(esp)).place(relx=0.95, rely=0.95, anchor="se")

    def execute_command(event=None):
        global last_command, last_validation_error
        global last_compile_error, last_runtime_error
        global last_executed_file

        last_validation_error = ""
        last_compile_error = ""
        last_runtime_error = ""

        command = command_box.get("insert linestart", "insert lineend").strip()

        if not command.startswith("->"):
            return "break"

        command = command.replace("->", "").strip()
        last_command = command

        # =============================
        # STEP 8 – EXIT SYSTEM
        # =============================

        # Exit only ESP
        if command.lower() == "exit":
            esp.destroy()  # close ESP window
            return "break"

        # Exit everything
        if command.lower() == "exit()":
            root.destroy()  # close entire application
            return "break"
            
        filename = command.replace("run", "").strip()
        last_executed_file = filename

        if not filename.endswith(".c"):
            last_validation_error = "File must have .c extension."
            messagebox.showerror("Error", "File must end with .c")
            return "break"

        file_path = os.path.join(PROJECT_PATH, filename)

        if not os.path.exists(file_path):
            last_validation_error = f"{filename} not found in PROJECT_PATH."
            messagebox.showerror("Error", "File not found!")
            return "break"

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
                last_compile_error = compile_process.stderr
                show_output_window("COMPILATION ERROR:\n\n" + compile_process.stderr)
                return "break"

            run_process = subprocess.run(
                "run_temp.exe",
                shell=True,
                cwd=PROJECT_PATH,
                capture_output=True,
                text=True
            )

            last_runtime_error = run_process.stderr
            show_output_window(run_process.stdout + run_process.stderr)

        except Exception as e:
            last_runtime_error = str(e)
            show_output_window(str(e))

        command_box.insert(tk.END, "\n-> ")
        return "break"
        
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

    tk.Button(code_window,
              text="HELP",
              bg="orange",
              command=lambda: open_help_window(code_window)).place(relx=0.95, rely=0.95, anchor="se")

# =============================
# WELCOME WINDOW
# =============================

def open_welcome_window(username):

    welcome = tk.Toplevel()
    welcome.title("WELCOME TO IIA GUI")
    welcome.geometry("700x650")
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
             justify="center").pack(pady=15)

    # =============================
    # DISPLAY CODE NAMES (NON CLICKABLE)
    # =============================

    tk.Label(welcome,
             text="1. Code 1 – Full_FFT_SHIFT_+_2D_FFT_SHIFT_+_FULL_FFT_SHIFT",
             fg="white",
             bg="black").pack(anchor="w", padx=40)

    tk.Label(welcome,
             text="2. Code 2 – FFT_2D_SHIFT",
             fg="white",
             bg="black").pack(anchor="w", padx=40)

    tk.Label(welcome,
             text="3. Code 3 – SHIFT_ARRAY_FFT",
             fg="white",
             bg="black").pack(anchor="w", padx=40)

    tk.Label(welcome,
             text="4. Code 4 – TEST_FFT_SHIFT",
             fg="white",
             bg="black").pack(anchor="w", padx=40)

    # =============================
    # BUTTON SECTION
    # =============================

    tk.Label(welcome,
             text="\nSELECT ANY PROGRAM",
             fg="yellow",
             bg="black",
             font=("Arial", 12, "bold")).pack(pady=10)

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

    # HELP BUTTON
    tk.Button(welcome,
              text="HELP",
              bg="orange",
              command=lambda: open_help_window(welcome)).place(relx=0.95, rely=0.95, anchor="se")


# =============================
# LOGIN FUNCTION
# =============================

def login():
    global attempts, last_login_error

    username = username_entry.get()
    password = password_entry.get()

    users = load_users()

    if username in users and users[username]["password"] == password:
        last_login_error = ""
        messagebox.showinfo("Success", "LOGIN SUCCESSFUL")
        root.withdraw()
        open_welcome_window(username)
    else:
        attempts += 1
        last_login_error = "Invalid username or password."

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

    tk.Button(register,
              text="HELP",
              bg="orange",
              command=lambda: open_help_window(register)).place(relx=0.95, rely=0.95, anchor="se")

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

tk.Button(root,
          text="HELP",
          bg="orange",
          command=lambda: open_help_window(root)).place(relx=0.95, rely=0.95, anchor="se")

root.mainloop()
