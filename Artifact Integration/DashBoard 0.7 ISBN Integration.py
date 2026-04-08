import tkinter as tk
import random
from tkinter import messagebox
from tkinter import ttk
from datetime import datetime, timedelta
import ISBN_Script as isbn_db  # Import your ISBN module


class LoginScreen:

    def __init__(self, root):

        self.root = root
        self.root.title("Library Login")
        self.root.geometry("300x250")

        tk.Label(root, text="Library System Login", font=("Helvetica", 14)).pack(pady=15)

        tk.Label(root, text="Username").pack()
        self.username_entry = tk.Entry(root)
        self.username_entry.pack(pady=5)

        tk.Label(root, text="Password").pack()
        self.password_entry = tk.Entry(root, show="*")
        self.password_entry.pack(pady=5)

        tk.Button(root, text="Login", command=self.login).pack(pady=15)

        # Accounts (In a real system, these would come from the database)
        self.users = {
            "librarian": ("1234", "librarian"),
            "student": ("abcd", "student")
        }

    def login(self):

        username = self.username_entry.get()
        password = self.password_entry.get()

        if username in self.users:

            correct_password, role = self.users[username]

            if password == correct_password:
                self.root.destroy()

                dashboard_root = tk.Tk()
                app = LibraryDashboardApp(dashboard_root, role)
                dashboard_root.mainloop()

                return

        messagebox.showerror("Login Failed", "Incorrect username or password")


class LibraryDashboardApp:
    def __init__(self, root, role):
        self.role = role
        self.root = root
        self.root.title("Library Dashboard")
        self.root.geometry("700x700")  # Slightly larger to accommodate ISBN field

        # Initialize database path
        self.db_path = "library.db"

        # Tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)
        tk.Button(root, text="Logout", command=self.logout).pack(pady=5)

        # ------------------- Dashboard Tab -------------------
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Dashboard")

        # Title for Dashboard Tab
        tk.Label(self.dashboard_frame, text="Library Dashboard", font=("Helvetica", 16)).pack(pady=10)

        # Manual Book Entry Section
        tk.Label(self.dashboard_frame, text="--- MANUAL BOOK ENTRY ---", font=("Helvetica", 10, "bold")).pack(pady=5)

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
        self.copies_entry.insert(0, "1")  # Default to 1 copy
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

        self.isbn_add_button = tk.Button(self.dashboard_frame, text="Add Book by ISBN", command=self.add_book_by_isbn)
        self.isbn_add_button.pack(pady=5)

        # Separator
        ttk.Separator(self.dashboard_frame, orient='horizontal').pack(fill='x', pady=10)

        # View Books Section
        tk.Button(self.dashboard_frame, text="Refresh Book List", command=self.view_books).pack(pady=5)

        # Restriction 2 / Sample generation button
        self.generate_button = tk.Button(self.dashboard_frame, text="Generate Test Books", command=self.generate_books)
        self.generate_button.pack(pady=5)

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

        tk.Label(self.checkout_frame, text="Borrower Username").pack()
        self.borrower_entry = tk.Entry(self.checkout_frame)
        self.borrower_entry.pack(pady=5)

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

        # Role Permissions
        if self.role == "student":
            self.add_button.config(state="disabled")
            self.isbn_add_button.config(state="disabled")
            self.generate_button.config(state="disabled")

        # Initial load of books
        self.view_books()

    # ------------------- ADD BOOK MANUALLY -------------------
    def add_book(self):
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

        # For manually added books, we don't have ISBN
        # Generate a placeholder ISBN or make it optional
        placeholder_isbn = f"MANUAL-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        book_data = {
            "title": title,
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

        borrower = self.borrower_entry.get().strip()

        if not borrower:
            messagebox.showerror("Error", "Enter borrower username")
            return

        # Use your checkout function
        success, message = isbn_db.checkout_book(self.db_path, book_id, borrower)

        if success:
            messagebox.showinfo("Success", message)
            self.checkout_id_entry.delete(0, tk.END)
            self.borrower_entry.delete(0, tk.END)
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

    # ------------------- Sample Data generation -------------------
    def generate_books(self):
        """Generate sample books (for testing)"""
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
                       TEXT,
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
                       TEXT,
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

    # Insert a sample customer if none exists
    cursor.execute("SELECT COUNT(*) FROM Customers")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
                       INSERT INTO Customers (Username, First_Name, Last_Name, Password, Email, Phone,
                                              Membership_Status, Outstanding_Balance)
                       VALUES ('student', 'Test', 'Student', 'abcd', 'student@test.com', '555-0100', 'Active', 0)
                       """)

    conn.commit()
    conn.close()

    # Start the application
    root = tk.Tk()
    login = LoginScreen(root)
    root.mainloop()