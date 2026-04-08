import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3 as sql
from datetime import datetime, timedelta
import ISBN_Script as isbn_db  # Your existing ISBN module


class LoginScreen:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Login")
        self.root.geometry("420x420")
        self.root.configure(bg="#f3f6fb")
        self.center_window(420, 420)

        self.db_path = "library.db"

        # Main card container
        self.main_frame = tk.Frame(root, bg="white")
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center", width=340)

        # Title
        tk.Label(
            self.main_frame,
            text="Library Login",
            font=("Segoe UI", 18, "bold"),
            bg="white"
        ).pack(pady=(25, 20))

        # Username
        tk.Label(
            self.main_frame,
            text="Username",
            font=("Segoe UI", 10),
            bg="white"
        ).pack(anchor="w", padx=40)
        self.username_entry = tk.Entry(self.main_frame, font=("Segoe UI", 11), bd=1, relief="solid")
        self.username_entry.pack(fill="x", padx=40, pady=5)

        # Password
        tk.Label(
            self.main_frame,
            text="Password",
            font=("Segoe UI", 10),
            bg="white"
        ).pack(anchor="w", padx=40, pady=(10, 0))
        self.password_entry = tk.Entry(self.main_frame, show="*", font=("Segoe UI", 11), bd=1, relief="solid")
        self.password_entry.pack(fill="x", padx=40, pady=5)

        # Role selection
        tk.Label(
            self.main_frame,
            text="Login as",
            font=("Segoe UI", 10),
            bg="white"
        ).pack(pady=(15, 5))
        self.role_var = tk.StringVar(value="customer")

        role_frame = tk.Frame(self.main_frame, bg="white")
        role_frame.pack(pady=5)

        self.customer_btn = tk.Button(
            role_frame,
            text="Customer",
            width=12,
            bg="#d1d5db",
            fg="black",
            activebackground="#c4c9d1",
            relief="flat",
            bd=0,
            font=("Segoe UI", 10, "bold"),
            command=lambda: self.select_role("customer")
        )
        self.staff_btn = tk.Button(
            role_frame,
            text="Staff",
            width=12,
            bg="#e5e7eb",
            fg="black",
            activebackground="#c4c9d1",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            command=lambda: self.select_role("staff")
        )
        self.customer_btn.pack(side="left", padx=4)
        self.staff_btn.pack(side="left", padx=4)

        # Login button
        login_btn = tk.Button(
            self.main_frame,
            text="Login",
            font=("Segoe UI", 11, "bold"),
            bg="#e5e7eb",
            fg="black",
            relief="flat",
            activebackground="#d1d5db",
            command=self.login
        )
        login_btn.pack(fill="x", padx=40, pady=(20, 10), ipady=6)

        # Signup section with clickable text
        signup_frame = tk.Frame(self.main_frame, bg="white")
        signup_frame.pack(pady=10)
        tk.Label(
            signup_frame,
            text="Don't have an account?",
            font=("Segoe UI", 9),
            bg="white",
            fg="gray"
        ).pack(side="left")
        signup_link = tk.Label(
            signup_frame,
            text=" Click here",
            font=("Segoe UI", 9, "underline"),
            fg="#4b5563",
            bg="white",
            cursor="hand2"
        )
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
            self.customer_btn.config(bg="#d1d5db", fg="black")
            self.staff_btn.config(bg="#e5e7eb", fg="black")
        else:
            self.staff_btn.config(bg="#d1d5db", fg="black")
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
                cursor.execute(
                    "SELECT Username, Password, Admin FROM Staff WHERE Username=? AND Password=?",
                    (username, password)
                )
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
                cursor.execute(
                    "SELECT Username, Password, Membership_Status FROM Customers WHERE Username=? AND Password=?",
                    (username, password)
                )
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

        tk.Label(
            main_frame,
            text="Create Account",
            font=("Segoe UI", 18, "bold"),
            bg="white"
        ).pack(pady=(25, 20))

        fields = [
            ("Username*", "username"),
            ("Password*", "password"),
            ("First Name*", "first_name"),
            ("Last Name*", "last_name"),
            ("Email", "email"),
            ("Phone", "phone"),
        ]

        entries = {}
        for label_text, field_name in fields:
            tk.Label(
                main_frame,
                text=label_text,
                font=("Segoe UI", 10),
                bg="white"
            ).pack(anchor="w", padx=40)

            entry = tk.Entry(
                main_frame,
                font=("Segoe UI", 11),
                bd=1,
                relief="solid",
                show="*" if field_name == "password" else None
            )
            entry.pack(fill="x", padx=40, pady=5)
            entries[field_name] = entry

        register_btn = tk.Button(
            main_frame,
            text="Create Account",
            font=("Segoe UI", 11, "bold"),
            bg="#e5e7eb",
            fg="white",
            relief="flat",
            command=lambda: self.submit_signup(entries, signup_window)
        )
        register_btn.pack(fill="x", padx=40, pady=(20, 10), ipady=6)

        return_btn= tk.Button(
            main_frame,
            text="Return to Login",
            font=("Segoe UI", 11, "bold"),
            bg="#e5e7eb",
            fg="black",
            relief="flat",
            command=lambda: self.return_to_login(signup_window)
        )
        return_btn.pack(fill="x", padx=40, pady=(0,10), ipady=6)


        tk.Label(
            main_frame,
            text="* Required fields",
            font=("Segoe UI", 9),
            bg="white",
            fg="gray"
        ).pack(pady=(0, 20))

        signup_window.mainloop()



    def return_to_login(self, signup_window):
        signup_window.destroy()
        new_root = tk.Tk()
        LoginScreen(new_root)
        new_root.mainloop()

    def submit_signup(self, entries, signup_window):
        required_fields = ["username", "password", "first_name", "last_name"]
        for field in required_fields:
            if not entries[field].get().strip():
                messagebox.showerror("Error", "Please fill in all required fields")
                return

        conn = sql.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT Username FROM Customers WHERE Username=?",
            (entries["username"].get().strip(),)
        )

        if cursor.fetchone():
            messagebox.showerror("Error", "Username already exists.")
            conn.close()
            return

        cursor.execute(
            """INSERT INTO Customers
               (Username, Password, First_Name, Last_Name, Email, Phone, Membership_Status, Outstanding_Balance)
               VALUES (?, ?, ?, ?, ?, ?, 'Active', 0)""",
            (
                entries["username"].get().strip(),
                entries["password"].get().strip(),
                entries["first_name"].get().strip(),
                entries["last_name"].get().strip(),
                entries["email"].get().strip(),
                entries["phone"].get().strip()
            )
        )

        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Account created successfully!")

        signup_window.destroy()

        # Opens Login screen after Registration
        new_root = tk.Tk()
        LoginScreen(new_root)
        new_root.mainloop()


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
        bottom_bar = tk.Frame(root, bg="#f3f6fb")
        bottom_bar.pack(fill="x", side="bottom", padx=16, pady=10)

        logout_btn = tk.Button(
            bottom_bar,
            text="Logout",
            command=self.logout
        )
        logout_btn.pack(side="right")

    # ------------------- Profile Tab -------------------
    def init_profile_tab(self):
        self.profile_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.profile_frame, text="Profile")

        # Main wrapper
        main_wrapper = tk.Frame(self.profile_frame, bg="#f3f6fb")
        main_wrapper.pack(fill="both", expand=True, padx=16, pady=16)

        # Left panel
        self.left_actions = tk.Frame(main_wrapper, bg="#f3f6fb", width=220)
        self.left_actions.pack(side=tk.LEFT, fill="y", padx=(0, 16))
        self.left_actions.pack_propagate(False)

        action_card = ttk.LabelFrame(self.left_actions, text="Return a Book")
        action_card.pack(fill="x", pady=(0, 12))

        tk.Label(action_card, text="Loan ID:", bg="white").pack(anchor="w", padx=12, pady=(12, 4))
        self.return_id_entry = tk.Entry(action_card)
        self.return_id_entry.pack(fill="x", padx=12, pady=(0, 10))

        tk.Button(action_card, text="Return Book", command=self.return_book).pack(fill="x", padx=12, pady=(0, 8))
        tk.Button(action_card, text="Simulate Overdue", command=self.simulate_overdue).pack(fill="x", padx=12, pady=(0, 8))
        tk.Button(action_card, text="Refresh Loans", command=self.view_my_loans).pack(fill="x", padx=12, pady=(0, 12))
        

        # Right panel
        self.right_info = tk.Frame(main_wrapper, bg="#f3f6fb")
        self.right_info.pack(side=tk.LEFT, fill="both", expand=True)

        # Info section
        self.info_frame = ttk.LabelFrame(self.right_info, text="Your Information")
        self.info_frame.pack(fill="x", pady=(0, 16))

        self.info_label = tk.Label(
            self.info_frame,
            justify="left",
            anchor="w",
            bg="white",
            padx=12,
            pady=12
        )
        self.info_label.pack(fill="x")

        # Loans section
        self.loans_frame = ttk.LabelFrame(self.right_info, text="Checked Out Books")
        self.loans_frame.pack(fill="both", expand=True)

        table_container = tk.Frame(self.loans_frame, bg="white")
        table_container.pack(fill="both", expand=True, padx=8, pady=8)

        self.loans_tree = ttk.Treeview(
            table_container,
            columns=("ID", "Title", "Author", "Due"),
            show="headings"
        )

        self.loans_tree.heading("ID", text="ID")
        self.loans_tree.heading("Title", text="Title")
        self.loans_tree.heading("Author", text="Customer" if self.is_staff else "Author")
        self.loans_tree.heading("Due", text="Due")

        self.loans_tree.column("ID", width=70, anchor="center")
        self.loans_tree.column("Title", width=320, anchor="w")
        self.loans_tree.column("Author", width=180, anchor="w")
        self.loans_tree.column("Due", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.loans_tree.yview)
        self.loans_tree.configure(yscrollcommand=scrollbar.set)

        self.loans_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.view_my_loans()
        self.load_profile_info()

    def load_profile_info(self):
        conn = isbn_db.get_db_connection(self.db_path)
        cursor = conn.cursor()

        if self.is_staff:
            self.info_label.config(
                text=f"Staff User: {self.username}\nRole: {self.role}\nLoan management view enabled.",
                fg="green"
            )
            conn.close()
            return

        cursor.execute(
            "SELECT First_Name, Last_Name, Email, Phone, Outstanding_Balance FROM Customers WHERE Username=?",
            (self.username,)
        )
        customer = cursor.fetchone()
        conn.close()

        if customer:
            name = customer[0] + " " + customer[1]
            email = customer[2]
            phone = customer[3]
            balance = customer[4]
            balance_color = "green" if balance == 0 else "red"
            self.info_label.config(
                text=f"Name: {name}\nEmail: {email}\nPhone: {phone}\nOutstanding Balance: ${balance}",
                fg=balance_color
            )

    def view_my_loans(self):
        for item in self.loans_tree.get_children():
            self.loans_tree.delete(item)

        conn = isbn_db.get_db_connection(self.db_path)
        cursor = conn.cursor()

        try:
            if self.is_staff:
                # Staff can view all active loans
                cursor.execute("""
                    SELECT l.Loan_Reference_ID, b.Title, c.Username, l.Due_Date
                    FROM Loans l
                    JOIN Books b ON l.Book_ID = b.ID
                    JOIN Customers c ON l.Customer_ID = c.ID
                    WHERE l.Status = 1
                    ORDER BY l.Due_Date
                """)
                loans = cursor.fetchall()
            else:
                # Customers only view their own active loans
                cursor.execute("SELECT ID FROM Customers WHERE Username = ?", (self.username,))
                customer_id = cursor.fetchone()

                if customer_id:
                    customer_id = customer_id[0]
                    cursor.execute("""
                        SELECT l.Loan_Reference_ID, b.Title, b.Author, l.Due_Date
                        FROM Loans l
                        JOIN Books b ON l.Book_ID = b.ID
                        WHERE l.Customer_ID = ? AND l.Status = 1
                        ORDER BY l.Due_Date
                    """, (customer_id,))
                    loans = cursor.fetchall()
                else:
                    loans = []

            if loans:
                for loan in loans:
                    self.loans_tree.insert("", tk.END, values=loan)
            else:
                self.loans_tree.insert("", tk.END, values=("No active loans", "", "", ""))

        finally:
            conn.close()



    def open_add_book_window(self):
        if not self.is_staff:
           return

        add_window = tk.Toplevel(self.root)
        add_window.title("Add Book")
        add_window.geometry("400x320")
        add_window.configure(bg="#f3f6fb")

        add_window.update_idletasks()
        width = 400
        height = 320
        x = (add_window.winfo_screenwidth() // 2) - (width // 2)
        y = (add_window.winfo_screenheight() // 2) - (height // 2)
        add_window.geometry(f"{width}x{height}+{x}+{y}")

        main_frame = tk.Frame(add_window, bg="white")
        main_frame.place(relx=0.5, rely=0.5, anchor="center", width=320)

        tk.Label(
           main_frame,
           text="Add Book",
           font=("Segoe UI", 16, "bold"),
           bg="white"
        ).pack(pady=(20, 15))

        tk.Label(main_frame, text="Title", font=("Segoe UI", 10), bg="white").pack(anchor="w", padx=30)
        title_entry = tk.Entry(main_frame, font=("Segoe UI", 11), bd=1, relief="solid")
        title_entry.pack(fill="x", padx=30, pady=5)

        tk.Label(main_frame, text="Author", font=("Segoe UI", 10), bg="white").pack(anchor="w", padx=30)
        author_entry = tk.Entry(main_frame, font=("Segoe UI", 11), bd=1, relief="solid")
        author_entry.pack(fill="x", padx=30, pady=5)

        tk.Label(main_frame, text="Copies", font=("Segoe UI", 10), bg="white").pack(anchor="w", padx=30)
        copies_entry = tk.Entry(main_frame, font=("Segoe UI", 11), bd=1, relief="solid")
        copies_entry.insert(0, "1")
        copies_entry.pack(fill="x", padx=30, pady=5)

        tk.Button(
           main_frame,
           text="Save Book",
           font=("Segoe UI", 10, "bold"),
           bg="#e5e7eb",
           fg="black",
           relief="flat",
           command=lambda: self.save_manual_book(
               add_window,
               title_entry.get().strip(),
               author_entry.get().strip(),
               copies_entry.get().strip()
            )
        ).pack(fill="x", padx=30, pady=(15, 20), ipady=6)


    def save_manual_book(self, window, title, author, copies):
        if not title or not author:
            messagebox.showerror("Error", "Please enter both title and author")
            return

        if not copies.isdigit() or int(copies) < 1:
            messagebox.showerror("Error", "Copies must be a positive number")
            return

        conn = isbn_db.get_db_connection(self.db_path)
        try:
            book_data = {
                "title": title,
                "author": author,
                "isbn": f"MANUAL-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
            }

            isbn_db.insert_or_update_book(conn, book_data, int(copies))
            messagebox.showinfo("Success", "Book added successfully")
            window.destroy()
            self.view_books_for_checkout()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add book: {e}")
        finally:
            conn.close()

    def return_book(self):
        loan_id = self.return_id_entry.get().strip()

        if not loan_id.isdigit():
            messagebox.showerror("Error", "Enter valid Loan ID")
            return

        conn = isbn_db.get_db_connection(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute(
                """SELECT Book_ID
                   FROM Loans
                   WHERE Loan_Reference_ID = ? AND Status = 1""",
                (loan_id,)
            )

            result = cursor.fetchone()

            if not result:
                messagebox.showerror("Error", "No active loan found")
                return

            book_id = result[0]

        except Exception as e:
            messagebox.showerror("Error", f"Failed to find loan: {str(e)}")
            return
        finally:
            conn.close()

        # Use existing backend function unchanged
        success, msg = isbn_db.return_book(self.db_path, int(book_id))

        if success:
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error", msg)

        self.return_id_entry.delete(0, tk.END)
        self.view_my_loans()
        self.load_profile_info()

    def simulate_overdue(self):
        loan_id = self.return_id_entry.get().strip()

        if not loan_id:
            messagebox.showerror("Error", "Enter Loan ID to simulate overdue")
            return

        conn = isbn_db.get_db_connection(self.db_path)
        cursor = conn.cursor()

        try:
            past_date = (datetime.now() - timedelta(days=14)).strftime("%Y-%m-%d")

            cursor.execute(
                """UPDATE Loans
                   SET Due_Date = ?
                   WHERE Loan_Reference_ID = ? AND Status = 1""",
                (past_date, loan_id)
            )

            if cursor.rowcount == 0:
                messagebox.showerror("Error", "No active loan found")
            else:
                conn.commit()
                messagebox.showinfo("Success", "Loan is now overdue for testing")
                self.view_my_loans()
                self.load_profile_info()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to simulate overdue: {str(e)}")
        finally:
            conn.close()

    # ------------------- Dashboard + Checkout Tab -------------------
    def init_dashboard_checkout_tab(self):
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Dashboard / Checkout")

        main_wrapper = tk.Frame(self.dashboard_frame, bg="#f3f6fb")
        main_wrapper.pack(fill="both", expand=True, padx=16, pady=16)

        # Left panel
        self.left_actions = tk.Frame(main_wrapper, bg="#f3f6fb", width=220)
        self.left_actions.pack(side=tk.LEFT, fill="y", padx=(0, 16))
        self.left_actions.pack_propagate(False)

        checkout_card = ttk.LabelFrame(self.left_actions, text="Checkout")
        checkout_card.pack(fill="x")

        tk.Label(checkout_card, text="Book ID:", bg="white").pack(anchor="w", padx=12, pady=(12, 4))
        self.checkout_id_entry = tk.Entry(checkout_card)
        self.checkout_id_entry.pack(fill="x", padx=12, pady=(0, 10))

        if self.is_staff:
            tk.Label(checkout_card, text="Customer Username:", bg="white").pack(anchor="w", padx=12, pady=(0, 4))
            self.borrower_entry = tk.Entry(checkout_card)
            self.borrower_entry.pack(fill="x", padx=12, pady=(0, 10))
        else:
            self.borrower_entry = None
            tk.Label(
                checkout_card,
                text=f"Checking out to: {self.username}",
                fg="blue",
                bg="white"
            ).pack(anchor="w", padx=12, pady=(0, 10))

        tk.Button(checkout_card, text="Checkout Book", command=self.checkout_book).pack(fill="x", padx=12, pady=(0, 8))
        tk.Button(checkout_card, text="Refresh Book List", command=self.view_books_for_checkout).pack(fill="x", padx=12, pady=(0, 12))
        tk.Button(checkout_card,text="Add Book",command=self.open_add_book_window).pack(fill="x", padx=12, pady=(0, 8))

        # Right panel
        self.right_info = tk.Frame(main_wrapper, bg="#f3f6fb")
        self.right_info.pack(side=tk.LEFT, fill="both", expand=True)

        self.books_frame = ttk.LabelFrame(self.right_info, text="Available Books")
        self.books_frame.pack(fill="both", expand=True)

        table_container = tk.Frame(self.books_frame, bg="white")
        table_container.pack(fill="both", expand=True, padx=8, pady=8)

        self.books_tree = ttk.Treeview(
            table_container,
            columns=("ID", "Title", "Author", "Available"),
            show="headings"
        )

        self.books_tree.heading("ID", text="ID")
        self.books_tree.heading("Title", text="Title")
        self.books_tree.heading("Author", text="Author")
        self.books_tree.heading("Available", text="Available")

        self.books_tree.column("ID", width=70, anchor="center")
        self.books_tree.column("Title", width=320, anchor="w")
        self.books_tree.column("Author", width=180, anchor="w")
        self.books_tree.column("Available", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.books_tree.yview)
        self.books_tree.configure(yscrollcommand=scrollbar.set)

        self.books_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.books_tree.bind("<Double-1>", self.checkout_selected_book)

        self.view_books_for_checkout()

    def view_books_for_checkout(self):
        for item in self.books_tree.get_children():
            self.books_tree.delete(item)

        books = isbn_db.get_all_books(self.db_path)
        for book in books:
            if book["available_copies"] > 0:
                available_text = f"{book['available_copies']}/{book['total_copies']}"
                self.books_tree.insert(
                    "",
                    tk.END,
                    values=(book["id"], book["title"], book["author"], available_text)
                )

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
    conn = isbn_db.get_db_connection("library1.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Books (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Title TEXT,
            Author TEXT,
            ISBN TEXT UNIQUE,
            total_copies INTEGER,
            available_copies INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Customers (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username TEXT UNIQUE,
            First_Name TEXT,
            Last_Name TEXT,
            Password TEXT,
            Email TEXT,
            Phone TEXT,
            Membership_Status TEXT,
            Outstanding_Balance INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Loans (
            Loan_Reference_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Book_ID INTEGER,
            Customer_ID INTEGER,
            Checkout_Date TEXT,
            Due_Date TEXT,
            Return_Date TEXT,
            Late_Fees INTEGER DEFAULT 0,
            Status INTEGER NOT NULL,
            FOREIGN KEY(Book_ID) REFERENCES Books(ID),
            FOREIGN KEY(Customer_ID) REFERENCES Customers(ID)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Staff (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Username TEXT UNIQUE,
            First_Name TEXT,
            Last_Name TEXT,
            Password TEXT,
            Admin TEXT
        )
    """)

    # Seed staff if table is empty
    cursor.execute("SELECT COUNT(*) FROM Staff")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO Staff (Username, First_Name, Last_Name, Password, Admin)
            VALUES
                ('librarian', 'Head', 'Librarian', '1234', 'yes'),
                ('staff1', 'Regular', 'Staff', '5678', 'no')
        """)

    # Seed customers if table is empty
    cursor.execute("SELECT COUNT(*) FROM Customers")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO Customers
            (Username, First_Name, Last_Name, Password, Email, Phone, Membership_Status, Outstanding_Balance)
            VALUES
                ('john_doe', 'John', 'Doe', 'pass123', 'john@email.com', '555-0101', 'Active', 0),
                ('jane_smith', 'Jane', 'Smith', 'pass456', 'jane@email.com', '555-0102', 'Active', 0)
        """)

    # Seed books if table is empty
    cursor.execute("SELECT COUNT(*) FROM Books")
    if cursor.fetchone()[0] == 0:
        sample_books = [
            ("1984", "George Orwell", "9780451524935", 3, 3),
            ("To Kill a Mockingbird", "Harper Lee", "9780061120084", 2, 2),
            ("The Great Gatsby", "F. Scott Fitzgerald", "9780743273565", 4, 4),
            ("Pride and Prejudice", "Jane Austen", "9780141439518", 2, 2),
            ("The Hobbit", "J.R.R. Tolkien", "9780547928227", 5, 5),
        ]

        cursor.executemany("""
            INSERT INTO Books (Title, Author, ISBN, total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?)
        """, sample_books)

    conn.commit()
    conn.close()

    root = tk.Tk()
    LoginScreen(root)
    root.mainloop()