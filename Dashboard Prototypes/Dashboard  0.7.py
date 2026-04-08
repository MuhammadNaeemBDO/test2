import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timedelta
import random

# ---------------- LOGIN SCREEN ----------------
class LoginScreen:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Login")
        self.root.geometry("400x300")
        self.root.configure(bg="#f4f6f8")

        tk.Label(root, text="Library System", font=("Segoe UI", 18, "bold")).pack(pady=10)
        tk.Label(root, text="Login", font=("Segoe UI", 12)).pack(pady=5)

        tk.Label(root, text="Username").pack()
        self.username_entry = tk.Entry(root)
        self.username_entry.pack(pady=5)

        tk.Label(root, text="Password").pack()
        self.password_entry = tk.Entry(root, show="*")
        self.password_entry.pack(pady=5)

        tk.Button(
            root,
            text="Login",
            command=self.login,
            font=("Segoe UI", 10, "bold"),
            bg="#4CAF50",
            fg="white",
            width=15
        ).pack(pady=15)

        # User accounts: username: (password, role)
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
                LibraryDashboardApp(dashboard_root, role)
                dashboard_root.mainloop()
                return
        messagebox.showerror("Login Failed", "Incorrect username or password")


# ---------------- DASHBOARD APP ----------------
class LibraryDashboardApp:
    def __init__(self, root, role):
        self.role = role
        self.root = root
        self.root.title("Library Dashboard")
        self.root.geometry("1200x700")
        self.root.configure(bg="#f4f6f8")

        # Fonts
        self.title_font = ("Segoe UI", 18, "bold")
        self.label_font = ("Segoe UI", 11)
        self.button_font = ("Segoe UI", 10, "bold")

        # ---------------- TABS ----------------
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True)

        # ---------------- DASHBOARD TAB ----------------
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Dashboard")

        # Split dashboard into left/right panels
        self.left_frame = ttk.Frame(self.dashboard_frame)
        self.left_frame.pack(side="left", fill="y", padx=10, pady=10)

        self.right_frame = ttk.Frame(self.dashboard_frame)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # ----- LEFT PANEL: FORM -----
        tk.Label(self.left_frame, text="Library Dashboard", font=self.title_font).pack(pady=15)

        tk.Label(self.left_frame, text="Book Title", font=self.label_font).pack(pady=(10,0))
        self.title_entry = tk.Entry(self.left_frame)
        self.title_entry.pack(pady=5)

        tk.Label(self.left_frame, text="Author", font=self.label_font).pack(pady=(5,0))
        self.author_entry = tk.Entry(self.left_frame)
        self.author_entry.pack(pady=5)

        tk.Label(self.left_frame, text="Year of Publication", font=self.label_font).pack(pady=(5,0))
        self.year_entry = tk.Entry(self.left_frame)
        self.year_entry.pack(pady=5)

        self.add_button = tk.Button(
            self.left_frame,
            text="Add Book",
            command=self.add_book,
            font=self.button_font,
            bg="#4CAF50",
            fg="white",
            width=20
        )
        self.add_button.pack(pady=5)

        self.generate_button = tk.Button(
            self.left_frame,
            text="Generate Test Books",
            command=self.generate_books,
            font=self.button_font,
            bg="#2196F3",
            fg="white",
            width=20
        )
        self.generate_button.pack(pady=5)

        tk.Button(
            self.left_frame,
            text="View Books",
            command=self.view_books,
            font=self.button_font,
            bg="#FFC107",
            fg="white",
            width=20,
            relief="raised",
            bd=3
        ).pack(pady=5)

        # ----- RIGHT PANEL: TREEVIEW -----
        columns = ("ID", "Title", "Author", "Year", "Status")
        self.books_tree = ttk.Treeview(
            self.right_frame,
            columns=columns,
            show="headings",
            height=25
        )
        for col in columns:
            self.books_tree.heading(col, text=col)
            self.books_tree.column(col, width=180)
        self.books_tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(self.right_frame, orient="vertical", command=self.books_tree.yview)
        self.books_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        # ---------------- CHECKOUT TAB ----------------
        self.checkout_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.checkout_frame, text="Checkout")

        self.checkout_left = ttk.Frame(self.checkout_frame)
        self.checkout_left.pack(side="left", fill="y", padx=10, pady=10)

        self.checkout_right = ttk.Frame(self.checkout_frame)
        self.checkout_right.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        tk.Label(self.checkout_left, text="Checkout Book", font=self.title_font).pack(pady=15)
        tk.Label(self.checkout_left, text="Borrower Name", font=self.label_font).pack(pady=(5,0))
        self.borrower_entry = tk.Entry(self.checkout_left)
        self.borrower_entry.pack(pady=5)

        tk.Label(self.checkout_left, text="Book ID", font=self.label_font).pack(pady=(5,0))
        self.checkout_id_entry = tk.Entry(self.checkout_left)
        self.checkout_id_entry.pack(pady=5)

        tk.Button(
            self.checkout_left,
            text="Checkout Book",
            command=self.checkout_book,
            font=self.button_font,
            bg="#673AB7",
            fg="white",
            width=20
        ).pack(pady=15)

        # ----- RIGHT PANEL: TREEVIEW FOR AVAILABLE BOOKS -----
        tk.Label(self.checkout_right, text="Available Books", font=self.label_font).pack(pady=5)
        checkout_columns = ("ID", "Title", "Author", "Year")
        self.checkout_tree = ttk.Treeview(
            self.checkout_right,
            columns=checkout_columns,
            show="headings",
            height=25
        )
        for col in checkout_columns:
            self.checkout_tree.heading(col, text=col)
            self.checkout_tree.column(col, width=180)
        self.checkout_tree.pack(side="left", fill="both", expand=True)

        checkout_scrollbar = ttk.Scrollbar(self.checkout_right, orient="vertical", command=self.checkout_tree.yview)
        self.checkout_tree.configure(yscrollcommand=checkout_scrollbar.set)
        checkout_scrollbar.pack(side="right", fill="y")

        self.checkout_tree.bind("<<TreeviewSelect>>", self.select_checkout_tree_book)

        # ---------------- RETURN TAB ----------------
        self.return_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.return_frame, text="Return")

        tk.Label(self.return_frame, text="Return Book", font=self.title_font).pack(pady=15)
        tk.Label(self.return_frame, text="Book ID", font=self.label_font).pack(pady=(5,0))
        self.return_id_entry = tk.Entry(self.return_frame)
        self.return_id_entry.pack(pady=5)

        tk.Button(
            self.return_frame,
            text="Return Book",
            command=self.return_book,
            font=self.button_font,
            bg="#FF5722",
            fg="white",
            width=20
        ).pack(pady=10)

        # ---------------- STORAGE ----------------
        self.books = []
        self.book_id_counter = 1
        self.sample_titles = [
            "The Lost City", "Hidden Truth", "Python Basics", "Mystery of Time",
            "Deep Space", "Ocean Secrets", "Silent Night", "Broken Code", "Future World", "Dark Forest"
        ]
        self.sample_authors = [
            "John Smith", "Emily Brown", "David Wilson", "Sarah Taylor",
            "Michael Lee", "Anna White", "James Clark", "Lisa Green"
        ]

        # Role restrictions
        if self.role == "student":
            self.add_button.config(state="disabled")
            self.generate_button.config(state="disabled")

        # ---------------- LOGOUT BUTTON AT BOTTOM ----------------
        self.bottom_frame = tk.Frame(root, bg="#f4f6f8")
        self.bottom_frame.pack(side="bottom", fill="x", pady=10)
        tk.Button(
            self.bottom_frame,
            text="Logout",
            command=self.logout,
            font=self.button_font,
            bg="#E53935",
            fg="white",
            width=20
        ).pack()

    # ---------------- ADD BOOK ----------------
    def add_book(self):
        title = self.title_entry.get()
        author = self.author_entry.get()
        year = self.year_entry.get()

        if not(title and author and year):
            messagebox.showerror("Error", "All fields must be filled out")
            return
        if not year.isdigit():
            messagebox.showerror("Error", "Year must be a number")
            return

        book = {
            "id": self.book_id_counter,
            "title": title,
            "author": author,
            "year": year,
            "available": True,
            "borrower": None,
            "checkout_date": None,
            "due_date": None
        }
        self.books.append(book)
        self.book_id_counter += 1
        self.clear_entries()
        messagebox.showinfo("Success", "Book added successfully!")

    # ---------------- VIEW BOOKS ----------------
    def view_books(self):
        self.books_tree.delete(*self.books_tree.get_children())
        self.checkout_tree.delete(*self.checkout_tree.get_children())

        for book in sorted(self.books, key=lambda x: x["id"]):
            status = "Available" if book["available"] else f"Due: {book['due_date'].strftime('%Y-%m-%d')}"

            # Dashboard tree: all books
            item_id = self.books_tree.insert("", tk.END, values=(book["id"], book["title"], book["author"], book["year"], status))
            if book["available"]:
                self.books_tree.item(item_id, tags=("available",))
            else:
                self.books_tree.item(item_id, tags=("checkedout",))

            # Checkout tree: only available books
            if book["available"]:
                checkout_id = self.checkout_tree.insert("", tk.END, values=(book["id"], book["title"], book["author"], book["year"]))
                self.checkout_tree.item(checkout_id, tags=("available",))

        # Row colors
        self.books_tree.tag_configure("available", background="#C8E6C9")
        self.books_tree.tag_configure("checkedout", background="#FFCDD2")
        self.checkout_tree.tag_configure("available", background="#C8E6C9")

    # ---------------- GENERATE BOOKS ----------------
    def generate_books(self):
        for _ in range(10):
            book = {
                "id": self.book_id_counter,
                "title": random.choice(self.sample_titles),
                "author": random.choice(self.sample_authors),
                "year": random.randint(1950, 2026),
                "available": True,
                "borrower": None,
                "checkout_date": None,
                "due_date": None
            }
            self.books.append(book)
            self.book_id_counter += 1
        self.view_books()
        messagebox.showinfo("Success", "Sample books generated!")

    # ---------------- CHECKOUT ----------------
    def checkout_book(self):
        try:
            book_id = int(self.checkout_id_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Enter valid Book ID")
            return

        borrower = self.borrower_entry.get().strip()
        if borrower == "":
            messagebox.showerror("Error", "Enter Borrower Name")
            return

        for book in self.books:
            if book["id"] == book_id:
                if not book["available"]:
                    messagebox.showerror("Error", "Book already checked out")
                    return
                book["available"] = False
                book["borrower"] = borrower
                book["checkout_date"] = datetime.now()
                book["due_date"] = datetime.now() + timedelta(days=14)
                messagebox.showinfo("Success", f"Book checked out!\nDue: {book['due_date'].strftime('%Y-%m-%d')}")
                self.view_books()
                self.checkout_id_entry.delete(0, tk.END)
                self.borrower_entry.delete(0, tk.END)
                return

        messagebox.showerror("Error", "Book ID not found")

    # ---------------- RETURN ----------------
    def return_book(self):
        try:
            book_id = int(self.return_id_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Enter valid Book ID")
            return

        for book in self.books:
            if book["id"] == book_id:
                if book["available"]:
                    messagebox.showerror("Error", "Book is not checked out")
                    return
                today = datetime.now()
                days_late = (today - book["due_date"]).days
                late_fee = max(0, days_late * 2)
                book["available"] = True
                book["borrower"] = None
                book["checkout_date"] = None
                book["due_date"] = None
                if late_fee > 0:
                    messagebox.showinfo("Late Fee", f"Book returned.\nLate Fee: ${late_fee}")
                else:
                    messagebox.showinfo("Success", "Book returned on time!")
                self.view_books()
                self.return_id_entry.delete(0, tk.END)
                return
        messagebox.showerror("Error", "Book ID not found")

    # ---------------- CHECKOUT TREE SELECTION ----------------
    def select_checkout_tree_book(self, event):
        selected_item = self.checkout_tree.selection()
        if selected_item:
            book_id = self.checkout_tree.item(selected_item[0])["values"][0]
            self.checkout_id_entry.delete(0, tk.END)
            self.checkout_id_entry.insert(0, book_id)

    # ---------------- LOGOUT ----------------
    def logout(self):
        self.root.destroy()
        login_root = tk.Tk()
        LoginScreen(login_root)
        login_root.mainloop()

    # ---------------- CLEAR ENTRIES ----------------
    def clear_entries(self):
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)


# ---------------- RUN ----------------
if __name__ == "__main__":
    root = tk.Tk()
    LoginScreen(root)
    root.mainloop()