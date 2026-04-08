import tkinter as tk
import random
from tkinter import messagebox
from tkinter import ttk
from datetime import datetime, timedelta
import ISBN_Script as isbn_db  # Import your ISBN module
import sqlite3 as sql


class LoginScreen:

    def __init__(self, root):

        self.root = root
        self.root.title("Library Login")
        self.root.geometry("300x350")  # Made taller to add signup option

        tk.Label(root, text="Library System Login", font=("Helvetica", 14)).pack(pady=15)

        tk.Label(root, text="Username").pack()
        self.username_entry = tk.Entry(root)
        self.username_entry.pack(pady=5)

        tk.Label(root, text="Password").pack()
        self.password_entry = tk.Entry(root, show="*")
        self.password_entry.pack(pady=5)

        # Role selection
        tk.Label(root, text="Login as:").pack(pady=5)
        self.role_var = tk.StringVar(value="customer")

        roles_frame = tk.Frame(root)
        roles_frame.pack(pady=5)

        tk.Radiobutton(roles_frame, text="Customer", variable=self.role_var, value="customer").pack(side=tk.LEFT,
                                                                                                    padx=10)
        tk.Radiobutton(roles_frame, text="Staff", variable=self.role_var, value="staff").pack(side=tk.LEFT, padx=10)

        tk.Button(root, text="Login", command=self.login).pack(pady=10)

        # Sign up option for customers
        tk.Label(root, text="Don't have an account?").pack(pady=5)
        tk.Button(root, text="Sign Up as Customer", command=self.open_signup).pack(pady=5)

        self.db_path = "library.db"

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_var.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        conn = None
        try:
            conn = sql.connect(self.db_path)
            cursor = conn.cursor()

            if role == "staff":
                # Check staff table
                cursor.execute("""
                               SELECT Username, Password, Admin
                               FROM Staff
                               WHERE Username = ?
                                 AND Password = ?
                               """, (username, password))

                result = cursor.fetchone()

                if result:
                    staff_username, staff_password, is_admin = result
                    # Determine role based on Admin field
                    user_role = "librarian" if is_admin and is_admin.lower() == "yes" else "staff"

                    self.root.destroy()
                    dashboard_root = tk.Tk()
                    app = LibraryDashboardApp(dashboard_root, user_role, username, is_staff=True)
                    dashboard_root.mainloop()
                    return
                else:
                    messagebox.showerror("Login Failed", "Invalid staff credentials")

            else:  # customer login
                # Check customers table
                cursor.execute("""
                               SELECT Username, Password, Membership_Status, Outstanding_Balance
                               FROM Customers
                               WHERE Username = ?
                                 AND Password = ?
                               """, (username, password))

                result = cursor.fetchone()

                if result:
                    customer_username, customer_password, membership_status, balance = result

                    # Check if membership is active
                    if membership_status != "Active":
                        messagebox.showerror("Login Failed", "Your membership is not active. Please contact staff.")
                        return

                    self.root.destroy()
                    dashboard_root = tk.Tk()
                    app = LibraryDashboardApp(dashboard_root, "customer", username, is_staff=False)
                    dashboard_root.mainloop()
                    return
                else:
                    messagebox.showerror("Login Failed", "Invalid customer credentials")

        except sql.Error as e:
            messagebox.showerror("Database Error", f"Error accessing database: {str(e)}")
        finally:
            if conn:
                conn.close()

    def open_signup(self):
        """Open signup window for new customers"""
        signup_window = tk.Toplevel(self.root)
        signup_window.title("Customer Sign Up")
        signup_window.geometry("400x500")

        # Center the signup window
        signup_window.transient(self.root)
        signup_window.grab_set()

        tk.Label(signup_window, text="New Customer Registration", font=("Helvetica", 14)).pack(pady=15)

        # Form fields
        fields = [
            ("Username*:", "username"),
            ("Password*:", "password"),
            ("First Name*:", "first_name"),
            ("Last Name*:", "last_name"),
            ("Email:", "email"),
            ("Phone:", "phone")
        ]

        entries = {}

        for label_text, field_name in fields:
            frame = tk.Frame(signup_window)
            frame.pack(pady=5)
            tk.Label(frame, text=label_text, width=15, anchor="e").pack(side=tk.LEFT, padx=5)

            if field_name == "password":
                entry = tk.Entry(frame, show="*")
            else:
                entry = tk.Entry(frame, width=25)

            entry.pack(side=tk.LEFT, padx=5)
            entries[field_name] = entry

        def submit_signup():
            # Validate required fields
            required_fields = ['username', 'password', 'first_name', 'last_name']
            for field in required_fields:
                if not entries[field].get().strip():
                    messagebox.showerror("Error", f"Please fill in all required fields")
                    return

            # Insert into database
            conn = None
            try:
                conn = sql.connect(self.db_path)
                cursor = conn.cursor()

                # Check if username already exists
                cursor.execute("SELECT Username FROM Customers WHERE Username = ?",
                               (entries['username'].get().strip(),))
                if cursor.fetchone():
                    messagebox.showerror("Error", "Username already exists. Please choose another.")
                    return

                # Insert new customer
                cursor.execute("""
                               INSERT INTO Customers (Username, Password, First_Name, Last_Name, Email, Phone,
                                                      Membership_Status, Outstanding_Balance)
                               VALUES (?, ?, ?, ?, ?, ?, 'Active', 0)
                               """, (
                                   entries['username'].get().strip(),
                                   entries['password'].get().strip(),
                                   entries['first_name'].get().strip(),
                                   entries['last_name'].get().strip(),
                                   entries['email'].get().strip(),
                                   entries['phone'].get().strip()
                               ))

                conn.commit()
                messagebox.showinfo("Success", "Registration successful! You can now log in.")
                signup_window.destroy()

            except sql.Error as e:
                messagebox.showerror("Database Error", f"Error creating account: {str(e)}")
            finally:
                if conn:
                    conn.close()

        tk.Button(signup_window, text="Register", command=submit_signup, bg="green", fg="white").pack(pady=20)
        tk.Label(signup_window, text="* Required fields", fg="gray").pack()


class LibraryDashboardApp:
    def __init__(self, root, role, username, is_staff=False):
        self.role = role
        self.username = username
        self.is_staff = is_staff
        self.root = root
        self.root.title(f"Library Dashboard - Logged in as: {username} ({role})")
        self.root.geometry("700x700")

        # Initialize database path
        self.db_path = "library.db"

        # Tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        # Logout button
        tk.Button(root, text="Logout", command=self.logout).pack(pady=5)

        # ------------------- Dashboard Tab -------------------
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Dashboard")

        # Title for Dashboard Tab
        tk.Label(self.dashboard_frame, text="Library Dashboard", font=("Helvetica", 16)).pack(pady=10)

        # Only show book entry sections for staff/librarian
        if self.is_staff:
            # Manual Book Entry Section
            tk.Label(self.dashboard_frame, text="--- MANUAL BOOK ENTRY ---", font=("Helvetica", 10, "bold")).pack(
                pady=5)

            tk.Label(self.dashboard_frame, text="Book Title").pack()
            self.title_entry = tk.Entry(self.dashboard_frame)
            self.title_entry.pack(pady=5)

            tk.Label(self.dashboard_frame, text="Author").pack()
            self.author_entry = tk.Entry(self.dashboard_frame)
            self.author_entry.pack(pady=5)

            tk.Label(self.dashboard_frame, text="Year of Publication").pack()
            self.year_entry = tk.Entry(self.dashboard_frame)
            self.year_entry.pack(pady=5)

            tk.Label(self.dashboard_frame, text="Number of Copies").pack()
            self.copies_entry = tk.Entry(self.dashboard_frame)
            self.copies_entry.insert(0, "1")
            self.copies_entry.pack(pady=5)

            self.add_button = tk.Button(self.dashboard_frame, text="Add Book Manually", command=self.add_book)
            self.add_button.pack(pady=5)

            # ISBN Book Entry Section
            tk.Label(self.dashboard_frame, text="--- ISBN BOOK ENTRY ---", font=("Helvetica", 10, "bold")).pack(pady=10)

            tk.Label(self.dashboard_frame, text="ISBN (10 or 13 digits)").pack()
            self.isbn_entry = tk.Entry(self.dashboard_frame)
            self.isbn_entry.pack(pady=5)

            tk.Label(self.dashboard_frame, text="Number of Copies").pack()
            self.isbn_copies_entry = tk.Entry(self.dashboard_frame)
            self.isbn_copies_entry.insert(0, "1")
            self.isbn_copies_entry.pack(pady=5)

            self.isbn_add_button = tk.Button(self.dashboard_frame, text="Add Book by ISBN",
                                             command=self.add_book_by_isbn)
            self.isbn_add_button.pack(pady=5)

            # Separator
            ttk.Separator(self.dashboard_frame, orient='horizontal').pack(fill='x', pady=10)

            # Sample generation button (staff only)
            self.generate_button = tk.Button(self.dashboard_frame, text="Generate Test Books",
                                             command=self.generate_books)
            self.generate_button.pack(pady=5)
        else:
            # Customer view - show welcome message and info
            tk.Label(self.dashboard_frame, text=f"Welcome, {username}!", font=("Helvetica", 14)).pack(pady=10)

            # Show customer info
            conn = isbn_db.get_db_connection(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                           SELECT First_Name, Last_Name, Email, Phone, Outstanding_Balance
                           FROM Customers
                           WHERE Username = ?
                           """, (username,))
            customer = cursor.fetchone()
            conn.close()

            if customer:
                info_frame = tk.Frame(self.dashboard_frame, relief="groove", bd=2)
                info_frame.pack(pady=10, padx=20, fill="x")

                tk.Label(info_frame, text="Your Information:", font=("Helvetica", 12, "bold")).pack(pady=5)
                tk.Label(info_frame, text=f"Name: {customer[0]} {customer[1]}").pack(anchor="w", padx=10)
                tk.Label(info_frame, text=f"Email: {customer[2]}").pack(anchor="w", padx=10)
                tk.Label(info_frame, text=f"Phone: {customer[3]}").pack(anchor="w", padx=10)

                balance_color = "red" if customer[4] > 0 else "green"
                tk.Label(info_frame, text=f"Outstanding Balance: ${customer[4]}", fg=balance_color,
                         font=("Helvetica", 10, "bold")).pack(anchor="w", padx=10, pady=5)

        # View Books Section (visible to everyone)
        tk.Button(self.dashboard_frame, text="Refresh Book List", command=self.view_books).pack(pady=5)

        # Book list display
        self.books_listbox = tk.Listbox(self.dashboard_frame, width=80, height=8)
        self.books_listbox.pack(pady=5)

        # ------------------- Checkout Tab -------------------
        self.checkout_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.checkout_frame, text="Checkout")

        tk.Label(self.checkout_frame, text="Checkout Book", font=("Helvetica", 14)).pack(pady=10)

        tk.Label(self.checkout_frame, text="Book ID").pack()
        self.checkout_id_entry = tk.Entry(self.checkout_frame)
        self.checkout_id_entry.pack(pady=5)

        if self.is_staff:
            # Staff can checkout for any customer
            tk.Label(self.checkout_frame, text="Customer Username").pack()
            self.borrower_entry = tk.Entry(self.checkout_frame)
            self.borrower_entry.pack(pady=5)
        else:
            # Customer automatically checked out to themselves
            self.borrower_entry = None
            tk.Label(self.checkout_frame, text=f"Checking out to: {username}", fg="blue").pack(pady=5)

        tk.Button(self.checkout_frame, text="Checkout Book", command=self.checkout_book).pack(pady=5)

        tk.Label(self.checkout_frame, text="Available Books").pack(pady=5)

        self.checkout_listbox = tk.Listbox(self.checkout_frame, width=80, height=10)
        self.checkout_listbox.pack(pady=5)

        self.checkout_listbox.bind("<<ListboxSelect>>", self.select_checkout_book)

        # ------------------- Return Tab -------------------
        self.return_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.return_frame, text="Return")

        tk.Label(self.return_frame, text="Return Book", font=("Helvetica", 14)).pack(pady=10)

        tk.Label(self.return_frame, text="Book ID").pack()
        self.return_id_entry = tk.Entry(self.return_frame)
        self.return_id_entry.pack(pady=5)

        tk.Button(self.return_frame, text="Return Book", command=self.return_book).pack(pady=5)

        tk.Label(self.return_frame, text="Return Status").pack(pady=5)
        self.return_status_label = tk.Label(self.return_frame, text="", fg="blue")
        self.return_status_label.pack(pady=5)

        # ------------------- My Loans Tab (for customers) -------------------
        if not self.is_staff:
            self.loans_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.loans_frame, text="My Loans")

            tk.Label(self.loans_frame, text="Your Current Loans", font=("Helvetica", 14)).pack(pady=10)

            self.loans_listbox = tk.Listbox(self.loans_frame, width=80, height=15)
            self.loans_listbox.pack(pady=10, padx=10)

            tk.Button(self.loans_frame, text="Refresh Loans", command=self.view_my_loans).pack(pady=5)

            # Load loans
            self.view_my_loans()

        # Sample Data for testing
        self.sample_titles = [
            "The lost City",
            "Hidden Truth",
            "Python Basics",
            "Mystery of Time",
            "Deep Space",
            "Ocean Secrets",
            "Silent Night",
            "Broken Code",
            "Future World",
            "Dark Forest"
        ]

        self.sample_authors = [
            "John Smith",
            "Emily Brown",
            "David Wilson",
            "Sarah Taylor",
            "Michael Lee",
            "Anna White",
            "James Clark",
            "Lisa Green"
        ]

        # Initial load of books
        self.view_books()

    # ------------------- VIEW MY LOANS (for customers) -------------------
    def view_my_loans(self):
        if hasattr(self, 'loans_listbox'):
            self.loans_listbox.delete(0, tk.END)

            conn = isbn_db.get_db_connection(self.db_path)
            cursor = conn.cursor()

            # Get customer ID
            cursor.execute("SELECT ID FROM Customers WHERE Username = ?", (self.username,))
            customer = cursor.fetchone()

            if customer:
                customer_id = customer[0]

                # Get active loans with book details
                cursor.execute("""
                               SELECT l.Loan_Reference_ID, b.Title, b.Author, l.Checkout_Date, l.Due_Date, l.Late_Fees
                               FROM Loans l
                                        JOIN Books b ON l.Book_ID = b.ID
                               WHERE l.Customer_ID = ?
                                 AND l.Status = 1
                               ORDER BY l.Due_Date
                               """, (customer_id,))

                loans = cursor.fetchall()

                if loans:
                    for loan in loans:
                        loan_id, title, author, checkout, due, fees = loan
                        # Calculate days remaining
                        due_date = datetime.strptime(due, "%Y-%m-%d")
                        days_left = (due_date - datetime.now()).days

                        if days_left < 0:
                            status = f"OVERDUE by {abs(days_left)} days"
                        else:
                            status = f"{days_left} days remaining"

                        text = f"ID:{loan_id} | {title[:40]} by {author[:20]} | Due: {due} | {status}"
                        self.loans_listbox.insert(tk.END, text)
                else:
                    self.loans_listbox.insert(tk.END, "No active loans")

            conn.close()

    # ------------------- ADD BOOK MANUALLY -------------------
    def add_book(self):
        if not self.is_staff:
            messagebox.showerror("Error", "Only staff can add books")
            return

        title = self.title_entry.get()
        author = self.author_entry.get()
        year = self.year_entry.get()
        copies = self.copies_entry.get()

        if not (title and author and year and copies):
            messagebox.showerror("Error", "All fields must be filled out")
            return

        if not year.isdigit():
            messagebox.showerror("Error", "Year must be a digit")
            return

        if not copies.isdigit() or int(copies) < 1:
            messagebox.showerror("Error", "Copies must be a positive number")
            return

        # For manually added books, create a placeholder ISBN
        placeholder_isbn = f"MANUAL-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        book_data = {
            "title": f"{title} ({year})",  # Add year to title for manual entries
            "author": author,
            "isbn": placeholder_isbn
        }

        conn = isbn_db.get_db_connection(self.db_path)
        try:
            isbn_db.insert_or_update_book(conn, book_data, int(copies))
            messagebox.showinfo("Success", f"Book added successfully with {copies} copy/copies")
            self.clear_entries()
            self.view_books()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add book: {str(e)}")
        finally:
            conn.close()

    # ------------------- ADD BOOK BY ISBN -------------------
    def add_book_by_isbn(self):
        if not self.is_staff:
            messagebox.showerror("Error", "Only staff can add books")
            return

        isbn = self.isbn_entry.get().strip()
        copies = self.isbn_copies_entry.get()

        if not isbn:
            messagebox.showerror("Error", "Please enter an ISBN")
            return

        if not copies.isdigit() or int(copies) < 1:
            messagebox.showerror("Error", "Copies must be a positive number")
            return

        # Show loading message
        messagebox.showinfo("Searching", f"Searching for ISBN: {isbn}\nThis may take a moment...")

        # Use your ISBN function
        result = isbn_db.add_book_by_isbn(self.db_path, isbn, int(copies))

        if result:
            book_data = result['book_data']
            messagebox.showinfo(
                "Success",
                f"Book added successfully!\n\nTitle: {book_data['title']}\n"
                f"Author: {book_data['author']}\n"
                f"Copies added: {copies}"
            )
            self.isbn_entry.delete(0, tk.END)
            self.isbn_copies_entry.delete(0, tk.END)
            self.isbn_copies_entry.insert(0, "1")
            self.view_books()
        else:
            messagebox.showerror("Error", "Book not found or error fetching data. Please check the ISBN and try again.")

    # ------------------- VIEW BOOKS -------------------
    def view_books(self):
        # Clear both listboxes
        self.books_listbox.delete(0, tk.END)
        self.checkout_listbox.delete(0, tk.END)

        # Get books from database
        books = isbn_db.get_all_books(self.db_path)

        for book in books:
            if book["available_copies"] > 0:
                status = f"Available ({book['available_copies']}/{book['total_copies']} copies)"
            else:
                status = "Checked Out (No copies available)"

            # Truncate long titles for display
            title_display = book['title'][:40] + "..." if len(book['title']) > 40 else book['title']

            text = f"ID:{book['id']} | {title_display} by {book['author']} | {status}"

            self.books_listbox.insert(tk.END, text)

            # Only show available books in checkout list
            if book["available_copies"] > 0:
                self.checkout_listbox.insert(tk.END, text)

    # ------------------- CHECKOUT BOOK -------------------
    def checkout_book(self):
        try:
            book_id = int(self.checkout_id_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Enter valid Book ID")
            return

        # Determine borrower
        if self.is_staff:
            borrower = self.borrower_entry.get().strip()
            if not borrower:
                messagebox.showerror("Error", "Enter customer username")
                return
        else:
            borrower = self.username  # Customer checking out to themselves

        # Use your checkout function
        success, message = isbn_db.checkout_book(self.db_path, book_id, borrower)

        if success:
            messagebox.showinfo("Success", message)
            self.checkout_id_entry.delete(0, tk.END)
            if self.borrower_entry:
                self.borrower_entry.delete(0, tk.END)

            # Refresh loans if customer
            if not self.is_staff:
                self.view_my_loans()
        else:
            messagebox.showerror("Error", message)

        self.view_books()

    # ------------------- RETURN BOOK -------------------
    def return_book(self):
        try:
            book_id = int(self.return_id_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Enter valid Book ID")
            return

        # Use your return function
        success, message = isbn_db.return_book(self.db_path, book_id)

        if success:
            self.return_status_label.config(text=message, fg="green")
            messagebox.showinfo("Success", message)
            self.return_id_entry.delete(0, tk.END)
        else:
            self.return_status_label.config(text=message, fg="red")
            messagebox.showerror("Error", message)

        self.view_books()

        # Refresh loans if customer
        if not self.is_staff:
            self.view_my_loans()

    # ------------------- Sample Data generation -------------------
    def generate_books(self):
        """Generate sample books (for testing)"""
        if not self.is_staff:
            messagebox.showerror("Error", "Only staff can generate books")
            return

        conn = isbn_db.get_db_connection(self.db_path)
        try:
            for i in range(5):  # Generate 5 sample books
                placeholder_isbn = f"SAMPLE-{datetime.now().strftime('%Y%m%d%H%M%S')}-{i}"
                book_data = {
                    "title": random.choice(self.sample_titles),
                    "author": random.choice(self.sample_authors),
                    "isbn": placeholder_isbn
                }
                isbn_db.insert_or_update_book(conn, book_data, random.randint(1, 3))

            messagebox.showinfo("Success", "5 sample books generated successfully!")
            self.view_books()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate books: {str(e)}")
        finally:
            conn.close()

    # ------------------- Book Selection for Checkout TAB-------------------
    def select_checkout_book(self, event):
        selection = self.checkout_listbox.curselection()

        if selection:
            selected_text = self.checkout_listbox.get(selection[0])
            # Extract book ID from the format "ID:123 | Title..."
            book_id = selected_text.split("|")[0].replace("ID:", "").strip()
            self.checkout_id_entry.delete(0, tk.END)
            self.checkout_id_entry.insert(0, book_id)

    # ------------------- LOGOUT -------------------
    def logout(self):
        self.root.destroy()
        login_root = tk.Tk()
        LoginScreen(login_root)
        login_root.mainloop()

    # ------------------- CLEAR ENTRIES -------------------
    def clear_entries(self):
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.copies_entry.delete(0, tk.END)
        self.copies_entry.insert(0, "1")


if __name__ == "__main__":
    # Create database tables if they don't exist
    conn = isbn_db.get_db_connection("library.db")
    cursor = conn.cursor()

    # Create Books table
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS "Books"
                   (
                       "ID"
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       "Title"
                       TEXT,
                       "Author"
                       TEXT,
                       "ISBN"
                       TEXT
                       UNIQUE,
                       "total_copies"
                       INTEGER,
                       "available_copies"
                       INTEGER
                   )
                   """)

    # Create Customers table
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS "Customers"
                   (
                       "ID"
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       "Username"
                       TEXT
                       UNIQUE,
                       "First_Name"
                       TEXT,
                       "Last_Name"
                       TEXT,
                       "Password"
                       TEXT,
                       "Email"
                       TEXT,
                       "Phone"
                       TEXT,
                       "Membership_Status"
                       TEXT,
                       "Outstanding_Balance"
                       INTEGER
                       DEFAULT
                       0
                   )
                   """)

    # Create Loans table
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS "Loans"
                   (
                       "Loan_Reference_ID"
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       "Book_ID"
                       INTEGER,
                       "Customer_ID"
                       INTEGER,
                       "Checkout_Date"
                       TEXT,
                       "Due_Date"
                       TEXT,
                       "Return_Date"
                       TEXT,
                       "Late_Fees"
                       INTEGER
                       DEFAULT
                       0,
                       "Status"
                       INTEGER
                       NOT
                       NULL,
                       FOREIGN
                       KEY
                   (
                       Book_ID
                   ) REFERENCES Books
                   (
                       ID
                   ),
                       FOREIGN KEY
                   (
                       Customer_ID
                   ) REFERENCES Customers
                   (
                       ID
                   )
                       )
                   """)

    # Create Staff table
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS "Staff"
                   (
                       "ID"
                       INTEGER
                       PRIMARY
                       KEY
                       AUTOINCREMENT,
                       "Username"
                       TEXT
                       UNIQUE,
                       "First_Name"
                       TEXT,
                       "Last_Name"
                       TEXT,
                       "Password"
                       TEXT,
                       "Admin"
                       TEXT
                   )
                   """)

    # Insert sample staff if none exists
    cursor.execute("SELECT COUNT(*) FROM Staff")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
                       INSERT INTO Staff (Username, First_Name, Last_Name, Password, Admin)
                       VALUES ('librarian', 'Head', 'Librarian', '1234', 'yes'),
                              ('staff1', 'Regular', 'Staff', '5678', 'no')
                       """)

    # Insert sample customer if none exists
    cursor.execute("SELECT COUNT(*) FROM Customers")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
                       INSERT INTO Customers (Username, First_Name, Last_Name, Password, Email, Phone,
                                              Membership_Status, Outstanding_Balance)
                       VALUES ('john_doe', 'John', 'Doe', 'pass123', 'john@email.com', '555-0101', 'Active', 0),
                              ('jane_smith', 'Jane', 'Smith', 'pass456', 'jane@email.com', '555-0102', 'Active', 0)
                       """)

    conn.commit()
    conn.close()

    # Start the application
    root = tk.Tk()
    login = LoginScreen(root)
    root.mainloop()