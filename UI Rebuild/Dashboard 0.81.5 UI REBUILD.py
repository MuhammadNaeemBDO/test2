import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3 as sql
import ISBN_Script as isbn_db  # Your existing ISBN module

class LoginScreen:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Login")
        self.root.geometry("420x420")
        self.root.configure(bg="#f3f6fb")
        self.center_window(420,420)
        
        
        
        self.db_path = "library.db"

        # Main card container
        self.main_frame = tk.Frame(root, bg="white")
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center", width=340)

        # Title
        tk.Label(self.main_frame, text="Library Login", font=("Segoe UI", 18, "bold"), bg="white").pack(pady=(25,20))

        # Username
        tk.Label(self.main_frame, text="Username", font=("Segoe UI", 10), bg="white").pack(anchor="w", padx=40)
        self.username_entry = tk.Entry(self.main_frame, font=("Segoe UI", 11), bd=1, relief="solid")
        self.username_entry.pack(fill="x", padx=40, pady=5)

        # Password
        tk.Label(self.main_frame, text="Password", font=("Segoe UI", 10), bg="white").pack(anchor="w", padx=40, pady=(10,0))
        self.password_entry = tk.Entry(self.main_frame, show="*", font=("Segoe UI", 11), bd=1, relief="solid")
        self.password_entry.pack(fill="x", padx=40, pady=5)

        # Role selection
        tk.Label(self.main_frame, text="Login as", font=("Segoe UI", 10), bg="white").pack(pady=(15,5))
        self.role_var = tk.StringVar(value="customer")

        role_frame = tk.Frame(self.main_frame, bg="white")
        role_frame.pack(pady=5)

        self.customer_btn = tk.Button(role_frame, text="Customer", width=12, bg="#4a6cf7", fg="white",
                                      relief="flat", font=("Segoe UI", 10), command=lambda: self.select_role("customer"))
        self.staff_btn = tk.Button(role_frame, text="Staff", width=12, bg="#e5e7eb", fg="black",
                                   relief="flat", font=("Segoe UI", 10), command=lambda: self.select_role("staff"))
        self.customer_btn.pack(side="left", padx=4)
        self.staff_btn.pack(side="left", padx=4)

        # Login button
        login_btn = tk.Button(self.main_frame, text="Login", font=("Segoe UI", 11, "bold"),
                              bg="#4a6cf7", fg="white", relief="flat", activebackground="#3b57c7",
                              command=self.login)
        login_btn.pack(fill="x", padx=40, pady=(20,10), ipady=6)

        # Signup section with clickable text
        signup_frame = tk.Frame(self.main_frame, bg="white")
        signup_frame.pack(pady=10)
        tk.Label(signup_frame, text="Don't have an account?", font=("Segoe UI", 9), bg="white", fg="gray").pack(side="left")
        signup_link = tk.Label(signup_frame, text=" Click here", font=("Segoe UI", 9, "underline"),
                               fg="#4a6cf7", bg="white", cursor="hand2")
        signup_link.pack(side="left")
        signup_link.bind("<Button-1>", lambda e: self.open_signup())
        signup_link.bind("<Enter>", lambda e: signup_link.config(fg="#2f4bd1"))
        signup_link.bind("<Leave>", lambda e: signup_link.config(fg="#4a6cf7"))


    def center_window(self, width, height):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def select_role(self, role):
        self.role_var.set(role)
        if role == "customer":
            self.customer_btn.config(bg="#4a6cf7", fg="white")
            self.staff_btn.config(bg="#e5e7eb", fg="black")
        else:
            self.staff_btn.config(bg="#4a6cf7", fg="white")
            self.customer_btn.config(bg="#e5e7eb", fg="black")

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_var.get()
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        conn = sql.connect(self.db_path)
        cursor = conn.cursor()
        try:
            if role == "staff":
                cursor.execute("SELECT Username, Password, Admin FROM Staff WHERE Username=? AND Password=?", (username, password))
                result = cursor.fetchone()
                if result:
                    _, _, is_admin = result
                    user_role = "librarian" if is_admin.lower() == "yes" else "staff"
                    self.root.destroy()
                    dashboard_root = tk.Tk()
                    LibraryDashboardApp(dashboard_root, user_role, username, is_staff=True)
                    dashboard_root.mainloop()
                    return
                else:
                    messagebox.showerror("Login Failed", "Invalid staff credentials")
            else:
                cursor.execute("SELECT Username, Password, Membership_Status FROM Customers WHERE Username=? AND Password=?", (username, password))
                result = cursor.fetchone()
                if result:
                    _, _, membership_status = result
                    if membership_status != "Active":
                        messagebox.showerror("Login Failed", "Your membership is not active.")
                        return
                    self.root.destroy()
                    dashboard_root = tk.Tk()
                    LibraryDashboardApp(dashboard_root, "customer", username, is_staff=False)
                    dashboard_root.mainloop()
                    return
                else:
                    messagebox.showerror("Login Failed", "Invalid customer credentials")
        finally:
            conn.close()

    def open_signup(self):
        # Close login window
        self.root.destroy()

        signup_window = tk.Tk()
        signup_window.title("Create Account")
        signup_window.geometry("420x520")
        signup_window.configure(bg="#f3f6fb")
        
        # Center the signup window
        signup_window.update_idletasks()
        width = signup_window.winfo_width()
        height = signup_window.winfo_height()
        x = (signup_window.winfo_screenwidth() // 2) - (width // 2)
        y = (signup_window.winfo_screenheight() // 2) - (height // 2)
        signup_window.geometry(f"+{x}+{y}")

        # Main card
        main_frame = tk.Frame(signup_window, bg="white")
        main_frame.place(relx=0.5, rely=0.5, anchor="center", width=340)

        tk.Label(main_frame, text="Create Account", font=("Segoe UI", 18, "bold"), bg="white").pack(pady=(25,20))

        fields = [("Username*", "username"), ("Password*", "password"), ("First Name*", "first_name"),
                  ("Last Name*", "last_name"), ("Email", "email"), ("Phone", "phone")]
        entries = {}
        for label_text, field_name in fields:
            tk.Label(main_frame, text=label_text, font=("Segoe UI", 10), bg="white").pack(anchor="w", padx=40)
            entry = tk.Entry(main_frame, font=("Segoe UI", 11), bd=1, relief="solid", show="*" if field_name=="password" else None)
            entry.pack(fill="x", padx=40, pady=5)
            entries[field_name] = entry

        # Register button
        register_btn = tk.Button(main_frame, text="Create Account", font=("Segoe UI", 11, "bold"),
                                 bg="#4a6cf7", fg="white", relief="flat",
                                 command=lambda: self.submit_signup(entries, signup_window))
        register_btn.pack(fill="x", padx=40, pady=(20,10), ipady=6)

        tk.Label(main_frame, text="* Required fields", font=("Segoe UI", 9), bg="white", fg="gray").pack(pady=(0,20))

        signup_window.mainloop()

    def submit_signup(self, entries, signup_window):
        required_fields = ["username", "password", "first_name", "last_name"]
        for field in required_fields:
            if not entries[field].get().strip():
                messagebox.showerror("Error", "Please fill in all required fields")
                return

        conn = sql.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT Username FROM Customers WHERE Username=?", (entries["username"].get().strip(),))
        if cursor.fetchone():
            messagebox.showerror("Error", "Username already exists.")
            conn.close()
            return

        cursor.execute("""INSERT INTO Customers
                          (Username, Password, First_Name, Last_Name, Email, Phone, Membership_Status, Outstanding_Balance)
                          VALUES (?, ?, ?, ?, ?, ?, 'Active', 0)""",
                       (entries["username"].get().strip(),
                        entries["password"].get().strip(),
                        entries["first_name"].get().strip(),
                        entries["last_name"].get().strip(),
                        entries["email"].get().strip(),
                        entries["phone"].get().strip()))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Account created successfully!")
        signup_window.destroy()

class LibraryDashboardApp:
    def __init__(self, root, role, username, is_staff=False):
        self.root = root
        self.role = role
        self.username = username
        self.is_staff = is_staff
        self.db_path = "library.db"
        self.root.title(f"Library Dashboard - Logged in as: {username} ({role})")
        self.root.geometry("1000x600")
        self.style = ttk.Style()
        self.style.configure("Treeview", rowheight=25, font=("Helvetica", 10))
        self.style.configure("TButton", font=("Helvetica", 10))

        # Notebook
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        self.init_profile_tab()
        self.init_dashboard_checkout_tab()

        # Logout button
        tk.Button(root, text="Logout", command=self.logout).pack(pady=5)

    # ------------------- Profile Tab -------------------
    def init_profile_tab(self):
        self.profile_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.profile_frame, text="Profile")

        # Left panel
        self.left_actions = tk.Frame(self.profile_frame, width=200)
        self.left_actions.pack(side=tk.LEFT, fill="y", padx=10, pady=10)
        tk.Label(self.left_actions, text="Return Book ID:").pack(pady=5)
        self.return_id_entry = tk.Entry(self.left_actions)
        self.return_id_entry.pack(pady=5)
        tk.Button(self.left_actions, text="Return Book", command=self.return_book).pack(pady=5)
        tk.Button(self.left_actions, text="Refresh Loans", command=self.view_my_loans).pack(pady=5)

        # Right panel
        self.right_info = tk.Frame(self.profile_frame)
        self.right_info.pack(side=tk.LEFT, fill="both", expand=True, padx=10, pady=10)

        self.info_frame = ttk.LabelFrame(self.right_info, text="Your Information")
        self.info_frame.pack(fill="x", pady=5)
        self.info_label = tk.Label(self.info_frame, justify="left", anchor="w")
        self.info_label.pack(fill="x", padx=10, pady=5)

        self.loans_frame = ttk.LabelFrame(self.right_info, text="Current Loans")
        self.loans_frame.pack(fill="both", expand=True, pady=5)
        self.loans_tree = ttk.Treeview(self.loans_frame, columns=("ID", "Title", "Author", "Due"), show="headings")
        for col in ("ID", "Title", "Author", "Due"):
            self.loans_tree.heading(col, text=col)
            self.loans_tree.column(col, width=150 if col != "Title" else 300)
        self.loans_tree.pack(fill="both", expand=True, padx=5, pady=5)

        self.view_my_loans()
        self.load_profile_info()

    def load_profile_info(self):
        conn = isbn_db.get_db_connection(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT First_Name, Last_Name, Email, Phone, Outstanding_Balance FROM Customers WHERE Username=?", (self.username,))
        customer = cursor.fetchone()
        conn.close()
        if customer:
            name, email, phone, balance = customer[0]+" "+customer[1], customer[2], customer[3], customer[4]
            balance_color = "green" if balance == 0 else "red"
            self.info_label.config(text=f"Name: {name}\nEmail: {email}\nPhone: {phone}\nOutstanding Balance: ${balance}", fg=balance_color)

    def view_my_loans(self):
        for item in self.loans_tree.get_children():
            self.loans_tree.delete(item)
        conn = isbn_db.get_db_connection(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT ID FROM Customers WHERE Username=?", (self.username,))
        customer_id = cursor.fetchone()
        if customer_id:
            customer_id = customer_id[0]
            cursor.execute("""SELECT l.Loan_Reference_ID, b.Title, b.Author, l.Due_Date
                              FROM Loans l JOIN Books b ON l.Book_ID=b.ID
                              WHERE l.Customer_ID=? AND l.Status=1""", (customer_id,))
            loans = cursor.fetchall()
            for loan in loans:
                self.loans_tree.insert("", tk.END, values=loan)
            if not loans:
                self.loans_tree.insert("", tk.END, values=("No active loans", "", "", ""))
        conn.close()

    def return_book(self):
        book_id = self.return_id_entry.get().strip()
        if not book_id.isdigit():
            messagebox.showerror("Error", "Enter valid Book ID")
            return
        success, msg = isbn_db.return_book(self.db_path, int(book_id))
        if success:
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error", msg)
        self.return_id_entry.delete(0, tk.END)
        self.view_my_loans()
        self.load_profile_info()

    # ------------------- Dashboard + Checkout Tab -------------------
    def init_dashboard_checkout_tab(self):
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Dashboard / Checkout")

        # Left panel for actions
        self.left_actions = tk.Frame(self.dashboard_frame, width=200)
        self.left_actions.pack(side=tk.LEFT, fill="y", padx=10, pady=10)

        tk.Label(self.left_actions, text="Book ID to Checkout:").pack(pady=5)
        self.checkout_id_entry = tk.Entry(self.left_actions)
        self.checkout_id_entry.pack(pady=5)

        if self.is_staff:
            tk.Label(self.left_actions, text="Customer Username:").pack(pady=5)
            self.borrower_entry = tk.Entry(self.left_actions)
            self.borrower_entry.pack(pady=5)
        else:
            self.borrower_entry = None
            tk.Label(self.left_actions, text=f"Checking out to: {self.username}", fg="blue").pack(pady=5)

        tk.Button(self.left_actions, text="Checkout Book", command=self.checkout_book).pack(pady=5)
        tk.Button(self.left_actions, text="Refresh Book List", command=self.view_books_for_checkout).pack(pady=5)

        # Right panel for table
        self.right_info = tk.Frame(self.dashboard_frame)
        self.right_info.pack(side=tk.LEFT, fill="both", expand=True, padx=10, pady=10)
        self.books_frame = ttk.LabelFrame(self.right_info, text="Available Books")
        self.books_frame.pack(fill="both", expand=True, pady=5)

        self.books_tree = ttk.Treeview(self.books_frame, columns=("ID", "Title", "Author", "Available"), show="headings")
        for col in ("ID", "Title", "Author", "Available"):
            self.books_tree.heading(col, text=col)
            self.books_tree.column(col, width=150 if col != "Title" else 300)
        self.books_tree.pack(fill="both", expand=True, padx=5, pady=5)
        self.books_tree.bind("<Double-1>", self.checkout_selected_book)

        self.view_books_for_checkout()

    def view_books_for_checkout(self):
        for item in self.books_tree.get_children():
            self.books_tree.delete(item)
        books = isbn_db.get_all_books(self.db_path)
        for book in books:
            if book["available_copies"] > 0:
                available_text = f"{book['available_copies']}/{book['total_copies']}"
                self.books_tree.insert("", tk.END, values=(book["id"], book["title"], book["author"], available_text))

    def checkout_book(self):
        book_id = self.checkout_id_entry.get().strip()
        if not book_id.isdigit():
            messagebox.showerror("Error", "Enter valid Book ID")
            return
        borrower = self.borrower_entry.get().strip() if self.borrower_entry else self.username
        if not borrower:
            messagebox.showerror("Error", "Enter customer username")
            return
        success, msg = isbn_db.checkout_book(self.db_path, int(book_id), borrower)
        if success:
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error", msg)
        self.checkout_id_entry.delete(0, tk.END)
        if self.borrower_entry:
            self.borrower_entry.delete(0, tk.END)
        self.view_books_for_checkout()
        self.view_my_loans()

    def checkout_selected_book(self, event):
        selection = self.books_tree.selection()
        if selection:
            book_id = self.books_tree.item(selection[0], "values")[0]
            self.checkout_id_entry.delete(0, tk.END)
            self.checkout_id_entry.insert(0, book_id)

    def logout(self):
        self.root.destroy()
        root = tk.Tk()
        LoginScreen(root)
        root.mainloop()


if __name__ == "__main__":
    # Initialize database tables if needed
    conn = isbn_db.get_db_connection("library.db")
    cursor = conn.cursor()
    cursor.execute("""CREATE TABLE IF NOT EXISTS Books (
                        ID INTEGER PRIMARY KEY AUTOINCREMENT,
                        Title TEXT, Author TEXT, ISBN TEXT UNIQUE,
                        total_copies INTEGER, available_copies INTEGER)""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS Customers (
                        ID INTEGER PRIMARY KEY AUTOINCREMENT,
                        Username TEXT UNIQUE, First_Name TEXT, Last_Name TEXT,
                        Password TEXT, Email TEXT, Phone TEXT,
                        Membership_Status TEXT, Outstanding_Balance INTEGER DEFAULT 0)""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS Loans (
                        Loan_Reference_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                        Book_ID INTEGER, Customer_ID INTEGER,
                        Checkout_Date TEXT, Due_Date TEXT, Return_Date TEXT,
                        Late_Fees INTEGER DEFAULT 0, Status INTEGER NOT NULL,
                        FOREIGN KEY(Book_ID) REFERENCES Books(ID),
                        FOREIGN KEY(Customer_ID) REFERENCES Customers(ID))""")
    cursor.execute("""CREATE TABLE IF NOT EXISTS Staff (
                        ID INTEGER PRIMARY KEY AUTOINCREMENT,
                        Username TEXT UNIQUE, First_Name TEXT, Last_Name TEXT,
                        Password TEXT, Admin TEXT)""")
    conn.commit()
    conn.close()

    root = tk.Tk()
    LoginScreen(root)
    root.mainloop()