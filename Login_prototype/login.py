import tkinter as tk
from tkinter import messagebox

# Store users (temporary database)
users = {
    "admin": {"password": "admin123", "role": "Admin"}
}

# ---------------- LOGIN FUNCTION ----------------
def login():
    username = login_username.get()
    password = login_password.get()
    role = role_var.get()

    if username in users:
        if users[username]["password"] == password:
            if users[username]["role"] == role:
                messagebox.showinfo("Success", f"Welcome {role} {username}!")
                open_dashboard(role)
            else:
                messagebox.showerror("Error", "Incorrect role selected")
        else:
            messagebox.showerror("Error", "Incorrect password")
    else:
        messagebox.showerror("Error", "User not found")

# ---------------- SIGNUP FUNCTION ----------------
def signup():
    username = signup_username.get()
    password = signup_password.get()
    role = signup_role.get()

    if username == "" or password == "":
        messagebox.showerror("Error", "All fields required")
        return

    if username in users:
        messagebox.showerror("Error", "User already exists")
    else:
        users[username] = {"password": password, "role": role}
        messagebox.showinfo("Success", "Account created successfully!")
        show_login()

# ---------------- DASHBOARD ----------------
def open_dashboard(role):
    dashboard = tk.Toplevel(root)
    dashboard.title(f"{role} Dashboard")
    dashboard.geometry("300x200")

    tk.Label(dashboard, text=f"{role} Dashboard", font=("Arial", 16)).pack(pady=50)

# ---------------- SWITCH SCREENS ----------------
def show_signup():
    login_frame.pack_forget()
    signup_frame.pack()

def show_login():
    signup_frame.pack_forget()
    login_frame.pack()

# ---------------- MAIN WINDOW ----------------
root = tk.Tk()
root.title("Library System")
root.geometry("400x350")

# ================= LOGIN FRAME =================
login_frame = tk.Frame(root)

tk.Label(login_frame, text="Login", font=("Arial", 18)).pack(pady=10)

tk.Label(login_frame, text="Username").pack()
login_username = tk.Entry(login_frame)
login_username.pack()

tk.Label(login_frame, text="Password").pack()
login_password = tk.Entry(login_frame, show="*")
login_password.pack()

role_var = tk.StringVar(value="Customer")

tk.Label(login_frame, text="Select Role").pack()
tk.Radiobutton(login_frame, text="Admin", variable=role_var, value="Admin").pack()
tk.Radiobutton(login_frame, text="Staff", variable=role_var, value="Staff").pack()
tk.Radiobutton(login_frame, text="Customer", variable=role_var, value="Customer").pack()

tk.Button(login_frame, text="Login", command=login).pack(pady=10)
tk.Button(login_frame, text="Go to Sign Up", command=show_signup).pack()

login_frame.pack()

# ================= SIGNUP FRAME =================
signup_frame = tk.Frame(root)

tk.Label(signup_frame, text="Sign Up", font=("Arial", 18)).pack(pady=10)

tk.Label(signup_frame, text="Username").pack()
signup_username = tk.Entry(signup_frame)
signup_username.pack()

tk.Label(signup_frame, text="Password").pack()
signup_password = tk.Entry(signup_frame, show="*")
signup_password.pack()

signup_role = tk.StringVar(value="Customer")

tk.Label(signup_frame, text="Select Role").pack()
tk.Radiobutton(signup_frame, text="Admin", variable=signup_role, value="Admin").pack()
tk.Radiobutton(signup_frame, text="Staff", variable=signup_role, value="Staff").pack()
tk.Radiobutton(signup_frame, text="Customer", variable=signup_role, value="Customer").pack()

tk.Button(signup_frame, text="Sign Up", command=signup).pack(pady=10)
tk.Button(signup_frame, text="Back to Login", command=show_login).pack()

# Start with login page
login_frame.pack()

# Run app
root.mainloop()