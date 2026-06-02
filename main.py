import tkinter as tk
from tkinter import messagebox
from tkinter import simpledialog
import json
import os
import subprocess
import hashlib

# =============================
# SETTINGS
# =============================
PROJECT_PATH = r"C:\IIA_GUI"
FFTW_FLAGS = r"-IC:\fftw -LC:\fftw -lfftw3 -lm"
USER_FILE = "users.json"
ADMIN_PASSWORD = "admin123"
ADMIN_NOTIFICATION_FILE = "admin_notifications.json"
HISTORY_FILE = "history.json"
SYSTEM_LOG_FILE = "system_log.json"


# Create admin notification file if not exists
if not os.path.exists(ADMIN_NOTIFICATION_FILE):
    with open(ADMIN_NOTIFICATION_FILE, "w") as f:
        json.dump([], f)

# Create history file if not exists
if not os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE, "w") as f:
        json.dump([], f)

if not os.path.exists(SYSTEM_LOG_FILE):
    with open(SYSTEM_LOG_FILE, "w") as f:
        json.dump([], f)

# =============================
# GLOBAL ERROR TRACKING SYSTEM 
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
        
# =============================
# SYSTEM LOG FUNCTION
# =============================

def write_system_log(action, performed_by, target_user=None, details=None):

    from datetime import datetime

    log_entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "performed_by": performed_by,
        "target_user": target_user,
        "details": details
    }

    with open(SYSTEM_LOG_FILE, "r") as f:
        logs = json.load(f)

    logs.append(log_entry)

    with open(SYSTEM_LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)


# =============================
# PASSWORD HASH FUNCTION
# =============================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


attempts = 0

# Ensure default admin exists
users = load_users()
if "admin" not in users:
    users["admin"] = {
        "password": hash_password(ADMIN_PASSWORD),
        "role": "admin",
        "blocked": False
    }
    save_users(users)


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
            explanation += "→ Header file that contains all the functions such as print(), def(), etc..."
        elif "int main" in code:
            explanation += "→ Main function, where the code is written and executed"
        elif "for" in code:
            explanation += "→ Loop used to repeat the operation by giving the codtitions"
        elif "while" in code:
            explanation += "→ While loop runs until condition becomes false.\n\n"
        elif "fftw_" in code:
            explanation += "→ FFTW library function performing Fourier Transform.\n\n"
        elif "malloc" in code:
            explanation += "→ Allocates dynamic memory allocation.\n\n"
        elif "free" in code:
            explanation += "→ Frees allocated memory allocation.\n\n"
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
            # =============================
            # SAVE EXECUTION HISTORY
            # =============================
            from datetime import datetime

            history_entry = {
                "username": username,
                "file_executed": filename,
                "date": datetime.now().strftime("%Y-%m-%d"),
                "time": datetime.now().strftime("%H:%M:%S")
            }

            with open(HISTORY_FILE, "r") as f:
                history_data = json.load(f)

            history_data.append(history_entry)

            with open(HISTORY_FILE, "w") as f:
                json.dump(history_data, f, indent=4)

            show_output_window(run_process.stdout + run_process.stderr)

        except Exception as e:
            last_runtime_error = str(e)
            show_output_window(str(e))

        command_box.insert(tk.END, "\n-> ")
        return "break"
        
    command_box.bind("<Return>", execute_command)

# =============================
# HISTORY VIEWER WINDOW
# =============================

def open_history_window():

    history_window = tk.Toplevel()
    history_window.title("EXECUTION HISTORY")
    history_window.geometry("800x600")
    history_window.configure(bg="black")

    tk.Label(history_window,
             text="EXECUTION HISTORY LOG",
             fg="white",
             bg="black",
             font=("Arial", 14, "bold")).pack(pady=10)

    text_area = tk.Text(history_window, bg="black", fg="cyan")
    text_area.pack(fill="both", expand=True)

    if not os.path.exists(HISTORY_FILE):
        text_area.insert("1.0", "No history file found.")
        text_area.config(state="disabled")
        return

    with open(HISTORY_FILE, "r") as f:
        history_data = json.load(f)

    if not history_data:
        text_area.insert("1.0", "No execution history available.")
    else:
        for entry in history_data:
            text_area.insert(tk.END,
                f"Username : {entry['username']}\n"
                f"File     : {entry['file_executed']}\n"
                f"Date     : {entry['date']}\n"
                f"Time     : {entry['time']}\n"
                "----------------------------------------\n"
            )

    text_area.config(state="disabled")
    # =============================
    # USER-WISE FILTER FEATURE
    # =============================

    def filter_by_user():

        username = simpledialog.askstring(
            "FILTER HISTORY",
            "Enter Username to Filter:"
        )

        if not username:
            return

        if not os.path.exists(HISTORY_FILE):
            messagebox.showerror("Error", "History file not found.")
            return

        with open(HISTORY_FILE, "r") as f:
            history_data = json.load(f)

        filtered_data = [
            entry for entry in history_data
            if entry["username"].lower() == username.lower()
        ]

        filter_window = tk.Toplevel(history_window)
        filter_window.title(f"HISTORY FOR {username}")
        filter_window.geometry("800x600")
        filter_window.configure(bg="black")

        tk.Label(filter_window,
                 text=f"EXECUTION HISTORY FOR USER: {username}",
                 fg="white",
                 bg="black",
                 font=("Arial", 14, "bold")).pack(pady=10)

        filter_text = tk.Text(filter_window, bg="black", fg="lime")
        filter_text.pack(fill="both", expand=True)

        if not filtered_data:
            filter_text.insert("1.0", "No execution history found for this user.")
        else:
            for entry in filtered_data:
                filter_text.insert(tk.END,
                    f"Username : {entry['username']}\n"
                    f"File     : {entry['file_executed']}\n"
                    f"Date     : {entry['date']}\n"
                    f"Time     : {entry['time']}\n"
                    "----------------------------------------\n"
                )

        filter_text.config(state="disabled")

    tk.Button(history_window,
              text="FILTER BY USERNAME",
              bg="green",
              fg="white",
              command=filter_by_user).pack(pady=5)

    # =============================
    # ADMIN CLEAR HISTORY FEATURE
    # =============================

    def clear_history():

        password = tk.simpledialog.askstring(
            "ADMIN AUTHENTICATION",
            "Enter Admin Password:",
            show="*"
        )

        if password == ADMIN_PASSWORD:

            if os.path.exists("history.json"):
                os.remove("history.json")

            messagebox.showinfo("Success", "History Cleared Successfully")

            history_window.destroy()

        else:
            messagebox.showerror("Error", "Incorrect Admin Password")


    tk.Button(history_window,
              text="CLEAR HISTORY (ADMIN ONLY)",
              bg="red",
              fg="white",
              command=clear_history).pack(pady=10)


# =============================
# EXECUTION STATISTICS DASHBOARD
# =============================

def open_statistics_dashboard():

    stats_window = tk.Toplevel()
    stats_window.title("EXECUTION STATISTICS DASHBOARD")
    stats_window.geometry("800x600")
    stats_window.configure(bg="black")

    tk.Label(stats_window,
             text="SYSTEM EXECUTION STATISTICS",
             fg="white",
             bg="black",
             font=("Arial", 16, "bold")).pack(pady=10)

    stats_text = tk.Text(stats_window, bg="black", fg="lime")
    stats_text.pack(fill="both", expand=True)

    if not os.path.exists(HISTORY_FILE):
        stats_text.insert("1.0", "No history file found.")
        stats_text.config(state="disabled")
        return

    with open(HISTORY_FILE, "r") as f:
        history_data = json.load(f)

    if not history_data:
        stats_text.insert("1.0", "No execution history available.")
        stats_text.config(state="disabled")
        return

    total_executions = len(history_data)

    user_counts = {}
    file_counts = {}

    for entry in history_data:
        user = entry["username"]
        file = entry["file_executed"]

        user_counts[user] = user_counts.get(user, 0) + 1
        file_counts[file] = file_counts.get(file, 0) + 1

    most_active_user = max(user_counts, key=user_counts.get)
    most_executed_file = max(file_counts, key=file_counts.get)

    stats_text.insert(tk.END, f"\nTOTAL EXECUTIONS : {total_executions}\n\n")
    stats_text.insert(tk.END, f"MOST ACTIVE USER : {most_active_user} ({user_counts[most_active_user]} runs)\n")
    stats_text.insert(tk.END, f"MOST EXECUTED FILE : {most_executed_file} ({file_counts[most_executed_file]} runs)\n\n")

    stats_text.insert(tk.END, "USER EXECUTION COUNTS:\n")
    stats_text.insert(tk.END, "-----------------------------\n")
    for user, count in user_counts.items():
        stats_text.insert(tk.END, f"{user} → {count}\n")

    stats_text.insert(tk.END, "\nFILE EXECUTION COUNTS:\n")
    stats_text.insert(tk.END, "-----------------------------\n")
    for file, count in file_counts.items():
        stats_text.insert(tk.END, f"{file} → {count}\n")

    stats_text.config(state="disabled")
    
# =============================
# ADMIN DASHBOARD WINDOW
# =============================

# =============================
# ADMIN NOTIFICATION VIEWER
# =============================

def open_admin_notifications():

    notif_window = tk.Toplevel()
    notif_window.title("ADMIN NOTIFICATIONS")
    notif_window.geometry("600x500")
    notif_window.configure(bg="black")

    tk.Label(notif_window,
             text="ASSISTANT ADMIN ACTION NOTIFICATIONS",
             fg="white",
             bg="black",
             font=("Arial", 14, "bold")).pack(pady=10)

    text_area = tk.Text(notif_window, bg="black", fg="cyan")
    text_area.pack(fill="both", expand=True)

    with open(ADMIN_NOTIFICATION_FILE, "r") as f:
        notifications = json.load(f)

    if not notifications:
        text_area.insert("1.0", "No notifications available.")
    else:
        for note in notifications:
            text_area.insert(tk.END,
                f"Action          : {note['action']}\n"
                f"Target User     : {note['target_user']}\n"
                f"Assistant Admin : {note['assistant_admin']}\n"
                f"Reason          : {note['reason']}\n"
                "------------------------------------------\n"
            )

    text_area.config(state="disabled")

def open_admin_dashboard(admin_username):
    users = load_users()
    role = users[admin_username].get("role")


    admin_window = tk.Toplevel()
    admin_window.title("ADMIN DASHBOARD")
    admin_window.geometry("600x600")
    admin_window.configure(bg="black")

    tk.Label(admin_window,
             text=f"ADMIN DASHBOARD - {admin_username}",
             fg="white",
             bg="black",
             font=("Arial", 16, "bold")).pack(pady=20)

    # =============================
    # VIEW ALL USERS
    # =============================

    def view_all_users():
        


        users = load_users()

        view_window = tk.Toplevel(admin_window)
        view_window.title("ALL REGISTERED USERS")
        view_window.geometry("500x500")
        view_window.configure(bg="black")

        text_area = tk.Text(view_window, bg="black", fg="cyan")
        text_area.pack(fill="both", expand=True)

        for username, details in users.items():
            role = details.get("role", "user")
            blocked = details.get("blocked", False)

            text_area.insert(tk.END,
                f"Username : {username}\n"
                f"Role     : {role}\n"
                f"Blocked  : {blocked}\n"
                "------------------------------------\n"
            )

        text_area.config(state="disabled")

    # =============================
    # BLOCK USER
    # =============================

    def block_user():

        username = simpledialog.askstring(
            "BLOCK USER",
            "Enter Username to Block:"
        )

        if not username:
            return

        reason = None

        if role == "assistant":
            reason = simpledialog.askstring(
            "BLOCK REASON",
            "Enter Reason for Blocking:"
        )

            if not reason:
                messagebox.showerror("Error", "Reason is required.")
                return


        if not reason:
            messagebox.showerror("Error", "Reason is required.")
            return

        users = load_users()

        if username in users:

            users[username]["blocked"] = True
            save_users(users)
            
            write_system_log(
                action="BLOCK_USER",
                performed_by=admin_username,
                target_user=username,
                details=f"Reason: {reason}" if role == "assistant" else "Blocked by Main Admin"
            )


            # Save notification for main admin
            if role == "assistant":
                with open(ADMIN_NOTIFICATION_FILE, "r") as f:
                    notifications = json.load(f)

                notifications.append({
                    "action": "BLOCK",
                    "target_user": username,
                    "assistant_admin": admin_username,
                    "reason": reason
                })

                with open(ADMIN_NOTIFICATION_FILE, "w") as f:
                    json.dump(notifications, f, indent=4)

                messagebox.showinfo("Success", f"{username} has been blocked.")

        else:
            messagebox.showerror("Error", "User not found.")


    # =============================
    # UNBLOCK USER
    # =============================

    def unblock_user():

        username = simpledialog.askstring(
            "UNBLOCK USER",
            "Enter Username to Unblock:"
        )

        if not username:
            return

        reason = None

        if role == "assistant":
            reason = simpledialog.askstring(
            "UNBLOCK REASON",
            "Enter Reason for Unblocking:"
        )

            if not reason:
                messagebox.showerror("Error", "Reason is required.")
                return


        if not reason:
            messagebox.showerror("Error", "Reason is required.")
            return

        users = load_users()

        if username in users:

            users[username]["blocked"] = False
            save_users(users)
            
            write_system_log(
                action="UNBLOCK_USER",
                performed_by=admin_username,
                target_user=username,
                details=f"Reason: {reason}" if role == "assistant" else "Unblocked by Main Admin"
            )


            # Save notification for main admin
            if role == "assistant":
                with open(ADMIN_NOTIFICATION_FILE, "r") as f:
                    notifications = json.load(f)

                notifications.append({
                    "action": "UNBLOCK",
                    "target_user": username,
                    "assistant_admin": admin_username,
                    "reason": reason
                })

                with open(ADMIN_NOTIFICATION_FILE, "w") as f:
                    json.dump(notifications, f, indent=4)

                messagebox.showinfo("Success", f"{username} has been unblocked.")

        else:
            messagebox.showerror("Error", "User not found.")

            
    # =============================
    # PROMOTE USER TO ASSISTANT ADMIN
    # =============================

    def promote_user():

        username = simpledialog.askstring(
            "PROMOTE USER",
            "Enter Username to Promote:"
        )

        if not username:
            return

        users = load_users()

        if username not in users:
            messagebox.showerror("Error", "User not found.")
            return

        if users[username].get("role") == "admin":
            messagebox.showerror("Error", "Cannot promote Main Admin.")
            return

        assistant_password = simpledialog.askstring(
            "SET ASSISTANT PASSWORD",
            f"Set Assistant Admin Password for {username}:",
            show="*"
        )

        if not assistant_password:
            messagebox.showerror("Error", "Assistant password required.")
            return

        users[username]["assistant_password"] = hash_password(assistant_password)
        users[username]["promotion_pending"] = True

        save_users(users)
        
        write_system_log(
            action="PROMOTE_TO_ASSISTANT",
            performed_by=admin_username,
            target_user=username,
            details="Assistant promotion initiated"
        )


        messagebox.showinfo("Success", f"{username} will receive promotion request on next login.")
        
    # =============================
    # REMOVE ASSISTANT ADMIN
    # =============================

    def remove_assistant():

        username = simpledialog.askstring(
            "REMOVE ASSISTANT ADMIN",
            "Enter Assistant Username to Remove:"
        )

        if not username:
            return

        users = load_users()

        if username not in users:
            messagebox.showerror("Error", "User not found.")
            return

        if users[username].get("role") != "assistant":
            messagebox.showerror("Error", "User is not an Assistant Admin.")
            return

        confirm = messagebox.askyesno(
            "CONFIRM REMOVAL",
            f"Are you sure you want to remove {username} from Assistant Admin?"
        )

        if not confirm:
            return

        # Remove assistant privileges
        users[username]["role"] = "user"
        users[username]["assistant_password"] = None
        users[username]["assistant_admin"] = False

        save_users(users)
        
        write_system_log(
            action="REMOVE_ASSISTANT_ADMIN",
            performed_by=admin_username,
            target_user=username,
            details="Assistant admin privileges revoked"
        )


        messagebox.showinfo("Success", f"{username} has been removed as Assistant Admin.")

        
        




    # =============================
    # VIEW STATISTICS
    # =============================

    def view_statistics():
        open_statistics_dashboard()


    # =============================
    # CLEAR HISTORY
    # =============================

    def clear_history():

        confirm = messagebox.askyesno(
            "CONFIRM",
            "Are you sure you want to clear execution history?"
        )

        if confirm:
            with open(HISTORY_FILE, "w") as f:
                json.dump([], f)

            messagebox.showinfo("Success", "Execution history cleared.")

    # =============================
    # BUTTONS
    # =============================

    # Always visible to both Admin and Assistant
    tk.Button(admin_window,
          text="VIEW ALL USERS",
          bg="blue",
          fg="white",
          width=25,
          command=view_all_users).pack(pady=10)

    tk.Button(admin_window,
          text="VIEW EXECUTION STATISTICS",
          bg="purple",
          fg="white",
          width=25,
          command=view_statistics).pack(pady=10)


    # Only Main Admin can see these
    # Main Admin and Assistant can block/unblock
    # =============================
    # BUTTON PERMISSIONS
    # =============================

    if role == "admin":

        # Admin sees everything

        tk.Button(admin_window,
              text="BLOCK USER",
              bg="red",
              fg="white",
              width=25,
              command=block_user).pack(pady=10)

        tk.Button(admin_window,
              text="UNBLOCK USER",
              bg="green",
              fg="white",
              width=25,
              command=unblock_user).pack(pady=10)

        tk.Button(admin_window,
              text="PROMOTE TO ASSISTANT ADMIN",
              bg="gold",
              fg="black",
              width=25,
              command=promote_user).pack(pady=10)

        tk.Button(admin_window,
              text="REMOVE ASSISTANT ADMIN",
              bg="pink",
              fg="black",
              width=25,
              command=remove_assistant).pack(pady=10)

        tk.Button(admin_window,
              text="VIEW ASSISTANT ACTIONS",
              bg="yellow",
              fg="black",
              width=25,
              command=open_admin_notifications).pack(pady=10)

        tk.Button(admin_window,
              text="CLEAR HISTORY",
              bg="orange",
              fg="white",
              width=25,
              command=clear_history).pack(pady=10)


    elif role == "assistant":

        # Assistant sees ONLY block/unblock

        tk.Button(admin_window,
              text="BLOCK USER",
              bg="red",
              fg="white",
              width=25,
              command=block_user).pack(pady=10)

        tk.Button(admin_window,
              text="UNBLOCK USER",
              bg="green",
              fg="white",
              width=25,
              command=unblock_user).pack(pady=10)
    
    # CLOSE APPLICATION BUTTON
    tk.Button(admin_window,
          text="CLOSE APPLICATION",
          bg="red",
          fg="white",
          width=30,
          command=root.destroy).pack(pady=20)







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

    

    tk.Button(code_window,
              text="EXECUTION",
              bg="red",
              fg="white",
              command=lambda: open_esp_window(username)
              ).pack(pady=10)
    
    #=============================
    # SAVE FILE FEATURE
    # =============================

    def save_file():
        content = text_area.get("1.0", tk.END)

        with open(file_path, "w") as f:
            f.write(content)

        messagebox.showinfo("Success", "File Saved Successfully!")

    tk.Button(code_window,
              text="SAVE",
              bg="green",
              fg="white",
              command=save_file).pack(pady=5)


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
    
    tk.Button(welcome,
          text="VIEW EXECUTION HISTORY",
          width=25,
          bg="blue",
          fg="white",
          command=open_history_window).pack(pady=15)
          
    tk.Button(welcome,
          text="VIEW STATISTICS DASHBOARD",
          width=25,
          bg="purple",
          fg="white",
          command=open_statistics_dashboard).pack(pady=5)
          
    tk.Button(
          welcome,
          text="Data Analysis GUI",
          width=30,
          bg="gray",
          fg="black",
          command=open_data_analysis_gui
        ).pack(pady=10)


    # HELP BUTTON
    tk.Button(welcome,
            text="HELP",
            bg="orange",
            command=lambda: open_help_window(welcome)).place(relx=0.95, rely=0.95, anchor="se")
              
    # CLOSE APPLICATION BUTTON
    tk.Button(welcome,
          text="CLOSE APPLICATION",
          bg="red",
          fg="white",
          width=30,
          command=root.destroy).pack(pady=20)
          
# =============================
# DATA ANALYSIS GUI - PART 2
# =============================
def open_data_analysis_gui():

    da = tk.Toplevel()
    da.title("Solar Speckle Data Analysis GUI")
    da.geometry("1450x780")
    da.configure(bg="#dcdcdc")
    
    default_font = ("Arial", 9)
    da.option_add("*Font", default_font)


    # =============================
    # MAIN LEFT + RIGHT CONTAINER
    # =============================

    # =============================
    # TOP BUTTON BAR
    # =============================

    top_bar = tk.Frame(da, bg="#dcdcdc")
    top_bar.pack(fill="x", pady=5)

    tk.Button(top_bar, text="Load target", width=18, bd=2, relief="groove").pack(side="left", padx=10)
    tk.Button(top_bar, text="Confirm", width=18, bd=2, relief="groove").pack(side="left", padx=10)
    tk.Button(top_bar, text="Compute", width=18, bd=2, relief="groove").pack(side="left", padx=10)
    tk.Button(top_bar, text="Save", width=18, bd=2, relief="groove").pack(side="left", padx=10)



    # =============================
    # MAIN BODY FRAME
    # =============================

    body_frame = tk.Frame(da, bg="#dcdcdc")
    body_frame.pack(fill="both", expand=True)

    body_frame.columnconfigure(0, weight=0)  # Left panel fixed
    body_frame.columnconfigure(1, weight=1)  # Right panel expandable


    # LEFT PANEL
    main_left = tk.Frame(body_frame, bg="#dcdcdc", width=600)
    main_left.pack(side="left", fill="y", padx=6, pady=6)
    main_left.pack_propagate(False)

    separator = tk.Frame(body_frame, width=2, bg="gray")
    separator.pack(side="left", fill="y")



    # =============================
    # BLOCK 1 — DATA LOADING (FULL MATCH)
    # =============================

    block1 = tk.LabelFrame(main_left,
                       text="Data Loading",
                       bg="#dcdcdc",
                       padx=6,
                       pady=6)
    block1.pack(fill="x", pady=4)

    # -------- TARGET --------
    tk.Button(block1, text="Load target", width=18).grid(row=0, column=0, padx=5, pady=4)

    tk.Label(block1, text="Size:", bg="#dcdcdc").grid(row=0, column=1)
    tk.Entry(block1, width=6).grid(row=0, column=2)
    tk.Entry(block1, width=6).grid(row=0, column=3)
    tk.Entry(block1, width=6).grid(row=0, column=4)

    tk.Button(block1, text="Show tar. header", width=15).grid(row=0, column=5, padx=5)

    tk.Label(block1, text="Target datacube :", bg="#dcdcdc").grid(row=1, column=0, sticky="w", padx=5)
    tk.Label(block1, text="Not loaded", bg="#dcdcdc").grid(row=1, column=2, columnspan=3, sticky="w")

    # -------- CALIBRATOR --------
    tk.Button(block1, text="Load calibrator", width=18).grid(row=2, column=0, padx=5, pady=4)

    tk.Label(block1, text="Size:", bg="#dcdcdc").grid(row=2, column=1)
    tk.Entry(block1, width=6).grid(row=2, column=2)
    tk.Entry(block1, width=6).grid(row=2, column=3)
    tk.Entry(block1, width=6).grid(row=2, column=4)

    tk.Button(block1, text="Show cal. header", width=15).grid(row=2, column=5, padx=5)

    tk.Label(block1, text="Calibrator datacube :", bg="#dcdcdc").grid(row=3, column=0, sticky="w", padx=5)
    tk.Label(block1, text="Not loaded", bg="#dcdcdc").grid(row=3, column=2, columnspan=3, sticky="w")

    # -------- CAL SPECTRUM --------
    tk.Button(block1, text="Load cal. spectrum", width=18).grid(row=4, column=0, padx=5, pady=4)

    tk.Label(block1, text="Size:", bg="#dcdcdc").grid(row=4, column=1)
    tk.Entry(block1, width=6).grid(row=4, column=2)
    tk.Entry(block1, width=6).grid(row=4, column=3)
    tk.Entry(block1, width=6).grid(row=4, column=4)

    tk.Button(block1, text="Show header", width=15).grid(row=4, column=5, padx=5)

    tk.Label(block1, text="Cal. amp. spec :", bg="#dcdcdc").grid(row=5, column=0, sticky="w", padx=5)
    tk.Label(block1, text="Not loaded", bg="#dcdcdc").grid(row=5, column=2, columnspan=3, sticky="w")

             
    # =============================
    # BLOCK 2 — PARAMETERS
    # =============================

    block2 = tk.LabelFrame(main_left,
                       text="Parameters",
                       bg="#dcdcdc",
                       padx=6,
                       pady=6)
    block2.pack(fill="x", pady=4)

    # Row 1
    tk.Label(block2, text="Pix(')", bg="#dcdcdc").grid(row=0, column=0, padx=5, pady=5)
    tk.Entry(block2, width=8).grid(row=0, column=1, padx=5)

    tk.Label(block2, text="Res(')", bg="#dcdcdc").grid(row=0, column=2, padx=5)
    tk.Entry(block2, width=8).grid(row=0, column=3, padx=5)

    tk.Label(block2, text="WL(mic)", bg="#dcdcdc").grid(row=0, column=4, padx=5)
    tk.Entry(block2, width=8).grid(row=0, column=5, padx=5)

    # Row 2
    tk.Label(block2, text="Dia(m)", bg="#dcdcdc").grid(row=1, column=0, padx=5, pady=5)
    tk.Entry(block2, width=8).grid(row=1, column=1, padx=5)

    tk.Label(block2, text="Seg(npix)", bg="#dcdcdc").grid(row=1, column=2, padx=5)
    tk.Entry(block2, width=8).grid(row=1, column=3, padx=5)

    tk.Label(block2, text="Seg.No.", bg="#dcdcdc").grid(row=1, column=4, padx=5)
    tk.Entry(block2, width=8).grid(row=1, column=5, padx=5)
    
    # =============================
    # BLOCK 3 — PROCESSING MODE
    # =============================

    block3 = tk.LabelFrame(main_left,
                       text="Processing Mode",
                       bg="#dcdcdc",
                       padx=6,
                       pady=6)
    block3.pack(fill="x", pady=4)

    process_var = tk.StringVar()

    tk.Radiobutton(block3, text="Amp.only",
               variable=process_var,
               value="amp",
               bg="#dcdcdc").grid(row=0, column=0, sticky="w", padx=10)

    tk.Radiobutton(block3, text="Autocorr.",
               variable=process_var,
               value="autocorr",
               bg="#dcdcdc").grid(row=0, column=1, sticky="w", padx=10)

    tk.Radiobutton(block3, text="Phase only",
               variable=process_var,
               value="phase",
               bg="#dcdcdc").grid(row=0, column=2, sticky="w", padx=10)

    tk.Radiobutton(block3, text="Image recon.",
               variable=process_var,
               value="recon",
               bg="#dcdcdc").grid(row=0, column=3, sticky="w", padx=10)


    # ===== Row 2 Checkboxes =====

    tk.Checkbutton(block3, text="Corr. PNB", bg="#dcdcdc").grid(row=1, column=0, sticky="w", padx=10)
    tk.Checkbutton(block3, text="App. PC", bg="#dcdcdc").grid(row=1, column=1, sticky="w", padx=10)
    tk.Checkbutton(block3, text="Use avg. img.", bg="#dcdcdc").grid(row=1, column=2, sticky="w", padx=10)
    tk.Checkbutton(block3, text="Calibrate", bg="#dcdcdc").grid(row=1, column=3, sticky="w", padx=10)

    # ===== Row 3 Checkboxes =====

    tk.Checkbutton(block3, text="Align_sub_images", bg="#dcdcdc").grid(row=2, column=0, sticky="w", padx=10)
    tk.Checkbutton(block3, text="Diagnose", bg="#dcdcdc").grid(row=2, column=1, sticky="w", padx=10)

                   
    

    

                   

    
   


                   
    # =============================
    # BLOCK 4 — RECONSTRUCTION OPTIONS
    # =============================

    block4 = tk.LabelFrame(main_left,
                           text="Reconstruction Options",
                           bg="#dcdcdc",
                           padx=6,
                           pady=6)
    block4.pack(fill="x", pady=4)

    recon_var = tk.StringVar()

    tk.Radiobutton(block4, text="Speckle Image",
                   variable=recon_var,
                   value="speckle",
                   bg="#dcdcdc").pack(anchor="w")

    tk.Radiobutton(block4, text="Power Spectrum",
                   variable=recon_var,
                   value="spectrum",
                   bg="#dcdcdc").pack(anchor="w")

    tk.Radiobutton(block4, text="Final Image",
                   variable=recon_var,
                   value="final",
                   bg="#dcdcdc").pack(anchor="w")
                   
    # =============================
    # BLOCK 5 — STATUS SECTION
    # =============================

    block5 = tk.LabelFrame(main_left,
                           text="Status",
                           bg="#dcdcdc",
                           padx=6,
                           pady=6)
    block5.pack(fill="x", pady=4)

    status_label = tk.Label(block5,
                            text="System Ready",
                            bg="#dcdcdc",
                            fg="green",
                            font=("Arial", 10, "bold"))
    status_label.pack(anchor="w", pady=5)
    
    
    # =============================
    # BLOCK 6 — ADVANCED GRID OPTIONS (XEROX COPY STYLE)
    # =============================

    block6 = tk.LabelFrame(main_left,
                           bg="#dcdcdc",
                           padx=6,
                           pady=6)
    block6.pack(fill="x", pady=4)

    # 4 Columns Layout
    col1 = tk.Frame(block6, bg="#dcdcdc")
    col1.grid(row=0, column=0, padx=6, sticky="n")

    col2 = tk.Frame(block6, bg="#dcdcdc")
    col2.grid(row=0, column=1, padx=6, sticky="n")

    col3 = tk.Frame(block6, bg="#dcdcdc")
    col3.grid(row=0, column=2, padx=6, sticky="n")

    col4 = tk.Frame(block6, bg="#dcdcdc")
    col4.grid(row=0, column=3, padx=6, sticky="n")

    # -------- COLUMN 1 --------
    tk.Label(col1, text="Apodize", bg="#dcdcdc", font=("Arial", 9, "bold")).pack(anchor="w")
    tk.Checkbutton(col1, text="100% Han.", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col1, text="20% Han.", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col1, text="30% Han.", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col1, text="50% Han.", bg="#dcdcdc").pack(anchor="w")

    # -------- COLUMN 2 --------
    tk.Label(col2, text="Best frames", bg="#dcdcdc", font=("Arial", 9, "bold")).pack(anchor="w")
    tk.Checkbutton(col2, text="25%", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col2, text="50%", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col2, text="75%", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col2, text="90%", bg="#dcdcdc").pack(anchor="w")

    # -------- COLUMN 3 --------
    tk.Label(col3, text="Truncate Bisp.", bg="#dcdcdc", font=("Arial", 9, "bold")).pack(anchor="w")
    tk.Checkbutton(col3, text="110", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col3, text="250", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col3, text="350", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col3, text="1000", bg="#dcdcdc").pack(anchor="w")

    # -------- COLUMN 4 --------
    tk.Label(col4, text="Eli. phasors", bg="#dcdcdc", font=("Arial", 9, "bold")).pack(anchor="w")
    tk.Checkbutton(col4, text="1-sigma", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col4, text="2-sigma", bg="#dcdcdc").pack(anchor="w")
    tk.Checkbutton(col4, text="3-sigma", bg="#dcdcdc").pack(anchor="w")


    # RIGHT PANEL
    main_right = tk.Frame(body_frame, bg="black", bd=3, relief="sunken")
    main_right.pack(side="right", fill="both", expand=True, padx=6, pady=6)
    main_right.pack_propagate(False)

    # RIGHT PANEL CONTROLS (MUST COME FIRST)
    control_frame = tk.Frame(main_right, bg="#dcdcdc", height=45, bd=1, relief="raised")
    control_frame.pack(fill="x")
    control_frame.pack_propagate(False)

    # Display Label
    tk.Label(control_frame, text="Display:",
             bg="#dcdcdc").pack(side="left", padx=10)

    display_option = tk.StringVar()
    display_option.set("Target data")
    tk.OptionMenu(control_frame, display_option,
                  "Target data", "Calibrator data").pack(side="left", padx=5)

    # Scale Label
    tk.Label(control_frame, text="Scale:",
             bg="#dcdcdc").pack(side="left", padx=15)

    scale_var = tk.StringVar()
    scale_var.set("linear")

    tk.OptionMenu(control_frame, scale_var,
                  "linear", "log").pack(side="left", padx=5)

    # Threshold Label
    tk.Label(control_frame, text="Threshold:",
             bg="#dcdcdc").pack(side="left", padx=15)

    # Threshold value box
    threshold_entry = tk.Entry(control_frame, width=4)
    threshold_entry.insert(0, "0")
    threshold_entry.pack(side="left", padx=5)

    # Threshold slider
    tk.Scale(control_frame,
             from_=0, to=100,
             orient="horizontal",
             length=180).pack(side="left", padx=5)




    # BLACK DISPLAY AREA (SCIENTIFIC SURFACE)

    # Inner scientific display frame
    display_inner = tk.Frame(main_right, bg="black", bd=1, relief="solid")
    display_inner.pack(fill="both", expand=True)

    display_canvas = tk.Canvas(
        display_inner,
        bg="black",
        bd=0,
        highlightthickness=0
    )
    display_canvas.pack(fill="both", expand=True)

    
    # =============================
    # RIGHT PANEL BOTTOM CONTROL STRIP
    # =============================

    right_bottom = tk.Frame(main_right, bg="#dcdcdc", height=55, bd=1, relief="raised")
    right_bottom.pack(fill="x")
    right_bottom.pack_propagate(False)

    # Display
    tk.Label(right_bottom, text="Display", bg="#dcdcdc").pack(side="left", padx=8)

    bottom_display_var = tk.StringVar()
    bottom_display_var.set("Target data")

    tk.OptionMenu(right_bottom,
                  bottom_display_var,
                  "Target data",
                  "Calibrator data").pack(side="left", padx=5)

    # Plot
    tk.Label(right_bottom, text="Plot", bg="#dcdcdc").pack(side="left", padx=8)

    plot_var = tk.StringVar()
    plot_var.set("frame first")

    tk.OptionMenu(right_bottom,
                  plot_var,
                  "frame first",
                  "frame last",
                  "average").pack(side="left", padx=5)

    # Load CT
    tk.Label(right_bottom, text="Load CT", bg="#dcdcdc").pack(side="left", padx=15)

    ct_entry = tk.Entry(right_bottom, width=5)
    ct_entry.insert(0, "0")
    ct_entry.pack(side="left", padx=5)

    # Scale
    tk.Label(right_bottom, text="Scale", bg="#dcdcdc").pack(side="left", padx=10)

    bottom_scale_var = tk.StringVar()
    bottom_scale_var.set("linear")

    tk.OptionMenu(right_bottom,
                  bottom_scale_var,
                  "linear",
                  "log").pack(side="left", padx=5)

    # Threshold
    tk.Label(right_bottom, text="Threshold", bg="#dcdcdc").pack(side="left", padx=10)

    tk.Scale(right_bottom,
             from_=0,
             to=100,
             orient="horizontal",
             length=150).pack(side="left", padx=5)


    # =============================
    # BOTTOM CONTROL PANEL (GRID STYLE - EXACT COPY)
    # =============================

    bottom_panel = tk.Frame(main_left, bg="#dcdcdc")
    bottom_panel.pack(fill="x", pady=8)

    # Row 1
    tk.Button(bottom_panel, text="Confirm", width=15).grid(row=0, column=0, padx=10, pady=5)
    tk.Button(bottom_panel, text="Cancel", width=15).grid(row=0, column=1, padx=10, pady=5)
    tk.Button(bottom_panel, text="Compute", width=15).grid(row=0, column=2, padx=10, pady=5)

    # Row 2
    tk.Button(bottom_panel, text="Close", width=15, command=da.destroy).grid(row=1, column=0, padx=10, pady=5)
    tk.Button(bottom_panel, text="Help", width=15).grid(row=1, column=1, padx=10, pady=5)
    tk.Button(bottom_panel, text="Save", width=15).grid(row=1, column=2, padx=10, pady=5)






# =============================
# LOGIN FUNCTION
# =============================

def login():
    global attempts, last_login_error

    username = username_entry.get()
    password = password_entry.get()

    users = load_users()

    if username in users:

        # Check if blocked
        if users[username].get("blocked", False):
            messagebox.showerror("Access Denied", "Your account has been blocked by Admin.")
            return

        # Check password
        # =============================
        # PASSWORD CHECK (USER OR ASSISTANT)
        # =============================

        user_password = users[username]["password"]
        assistant_password = users[username].get("assistant_password")

        # =============================
        # PASSWORD CHECK (HASHED)
        # =============================

        # Check normal user password
        if hash_password(password) == user_password:
            login_mode = "user"

        # Check assistant admin password (if exists)
        elif assistant_password and hash_password(password) == assistant_password:
            login_mode = "assistant"

        else:
            attempts += 1
            last_login_error = "Invalid password."

            if attempts < 4:
                messagebox.showerror("Error", f"INVALID PASSWORD !! Attempt {attempts}/3")
            else:
                messagebox.showerror("SECURITY ALERT", "Access Denied.")
                root.destroy()
            return



        # =============================
        # LOGIN SUCCESS
        # =============================

        last_login_error = ""
        messagebox.showinfo("Success", "LOGIN SUCCESSFUL")

        root.withdraw()
        
        write_system_log(
            action="LOGIN_SUCCESS",
            performed_by=username,
            target_user=username,
            details=f"Login mode: {login_mode}"
        )



        # =============================
        # PROMOTION CHECK
        # =============================

        if users[username].get("promotion_pending", False):

            accept = messagebox.askyesno(
                "Promotion Offer",
                "You have been promoted to Assistant Admin.\nDo you accept?"
            )

            if accept:
                users[username]["role"] = "assistant"
                users[username]["promotion_pending"] = False
                save_users(users)
                
                write_system_log(
                    action="ASSISTANT_PROMOTION_ACCEPTED",
                    performed_by=username,
                    target_user=username,
                    details="Assistant admin role activated"
                )


                messagebox.showinfo("Success", "You are now Assistant Admin.")

            else:
                users[username]["promotion_pending"] = False
                save_users(users)
                messagebox.showinfo("Info", "Promotion declined.")


        # =============================
        # OPEN CORRECT WINDOW
        # =============================

        if login_mode == "assistant":
            open_admin_dashboard(username)

        elif users[username].get("role") == "admin":

            # Show assistant notifications
            with open(ADMIN_NOTIFICATION_FILE, "r") as f:
                notifications = json.load(f)

            if notifications:
                message = "ASSISTANT ADMIN ACTION REPORT:\n\n"

                for note in notifications:
                    message += (
                        f"Action: {note['action']}\n"
                        f"Target User: {note['target_user']}\n"
                        f"Assistant: {note['assistant_admin']}\n"
                        f"Reason: {note['reason']}\n"
                        "-----------------------------\n"
                    )

                messagebox.showinfo("Assistant Admin Activity Report", message)

                # Clear notifications after showing
                with open(ADMIN_NOTIFICATION_FILE, "w") as f:
                    json.dump([], f)

            open_admin_dashboard(username)

        else:
            open_welcome_window(username)

    else:
        attempts += 1
        last_login_error = "User not found."

        write_system_log(
            action="LOGIN_FAILED",
            performed_by=username,
            details="User not found"
        )

        if attempts < 4:
            messagebox.showerror("Error", f"USER NOT FOUND !! Attempt {attempts}/3")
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

        users[username] = {
            "password": hash_password(password),
            "role": "user",
            "blocked": False,
            "assistant_admin": False,
            "promotion_pending": False
        }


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
          text="CLOSE APPLICATION",
          bg="red",
          fg="white",
          width=25,
          command=root.destroy).pack(pady=20)


tk.Button(root,
          text="HELP",
          bg="orange",
          command=lambda: open_help_window(root)).place(relx=0.95, rely=0.95, anchor="se")

root.mainloop()
