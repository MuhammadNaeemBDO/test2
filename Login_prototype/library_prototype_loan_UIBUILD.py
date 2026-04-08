import sqlite3
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

DB_NAME = "prototype_library6.db"
LATE_FEE_PER_DAY = 1
MAX_ALLOWED_BALANCE = 10

BG_COLOR = "#f3f6fb"
CARD_COLOR = "white"
PRIMARY_BLUE = "#4a6cf7"
PRIMARY_BLUE_HOVER = "#3b57c7"
TEXT_COLOR = "#1f2937"


# ---------------- DATABASE SETUP ----------------

def initialize_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            total_copies INTEGER NOT NULL,
            available_copies INTEGER NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            customer_id INTEGER NOT NULL,
            checkout_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            return_date TEXT,
            late_fee REAL DEFAULT 0,
            returned INTEGER DEFAULT 0
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            balance REAL DEFAULT 0
        )
    """)

    cursor.execute("SELECT COUNT(*) FROM Books")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO Books (title, author, total_copies, available_copies) VALUES ('Python Basics', 'John Doe', 3, 3)")
        cursor.execute("INSERT INTO Books (title, author, total_copies, available_copies) VALUES ('Database Systems', 'Jane Smith', 2, 2)")
        cursor.execute("INSERT INTO Books (title, author, total_copies, available_copies) VALUES ('AI Fundamentals', 'Alan Turing', 1, 1)")

    conn.commit()
    conn.close()


# ---------------- DATA LOADING ----------------

def load_books():
    for row in tree_books.get_children():
        tree_books.delete(row)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, available_copies FROM Books")
    books = cursor.fetchall()
    conn.close()

    for book in books:
        tree_books.insert("", "end", values=book)


def load_customers():
    for row in tree_customers.get_children():
        tree_customers.delete(row)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, balance FROM Customers")
    customers = cursor.fetchall()
    conn.close()

    for customer in customers:
        tree_customers.insert("", "end", values=customer)


def load_loans():
    for row in tree_loans.get_children():
        tree_loans.delete(row)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT Loans.id, Books.title, Customers.name, Loans.due_date
        FROM Loans
        JOIN Books ON Loans.book_id = Books.id
        JOIN Customers ON Loans.customer_id = Customers.id
        WHERE Loans.returned = 0
    """)

    loans = cursor.fetchall()
    conn.close()

    for loan in loans:
        loan_id, book, customer, due_date = loan
        due_date_obj = datetime.strptime(due_date, "%Y-%m-%d")

        if datetime.now() > due_date_obj:
            tree_loans.insert("", "end", values=loan, tags=("overdue",))
        else:
            tree_loans.insert("", "end", values=loan)


# ---------------- CORE FUNCTIONS ----------------

def checkout_book():
    book_id = entry_book_id.get().strip()
    customer_id = entry_customer_id.get().strip()

    if not book_id or not customer_id:
        messagebox.showerror("Error", "Fill all fields")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT available_copies FROM Books WHERE id = ?", (book_id,))
    book = cursor.fetchone()

    if not book or book[0] <= 0:
        messagebox.showerror("Error", "Book not available")
        conn.close()
        return

    cursor.execute("SELECT balance FROM Customers WHERE id = ?", (customer_id,))
    customer = cursor.fetchone()

    if not customer:
        messagebox.showerror("Error", "Customer not found")
        conn.close()
        return

    if customer[0] > MAX_ALLOWED_BALANCE:
        messagebox.showerror("Error", "Outstanding balance too high")
        conn.close()
        return

    checkout_date = datetime.now()
    due_date = checkout_date + timedelta(days=14)

    cursor.execute("""
        INSERT INTO Loans (book_id, customer_id, checkout_date, due_date)
        VALUES (?, ?, ?, ?)
    """, (
        book_id,
        customer_id,
        checkout_date.strftime("%Y-%m-%d"),
        due_date.strftime("%Y-%m-%d")
    ))

    cursor.execute("""
        UPDATE Books
        SET available_copies = available_copies - 1
        WHERE id = ?
    """, (book_id,))

    conn.commit()
    conn.close()

    messagebox.showinfo("Success", f"Book checked out successfully.\nDue Date: {due_date.strftime('%Y-%m-%d')}")
    entry_book_id.delete(0, tk.END)
    entry_customer_id.delete(0, tk.END)
    load_books()
    load_loans()


def return_book():
    loan_id = entry_loan_id.get().strip()

    if not loan_id:
        messagebox.showerror("Error", "Enter Loan ID")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT book_id, customer_id, due_date
        FROM Loans
        WHERE id = ? AND returned = 0
    """, (loan_id,))
    loan = cursor.fetchone()

    if not loan:
        messagebox.showerror("Error", "No active loan found")
        conn.close()
        return

    book_id, customer_id, due_date = loan
    due_date = datetime.strptime(due_date, "%Y-%m-%d")
    return_date = datetime.now()

    days_late = (return_date - due_date).days
    late_fee = max(0, days_late * LATE_FEE_PER_DAY)

    cursor.execute("""
        UPDATE Loans
        SET return_date = ?, late_fee = ?, returned = 1
        WHERE id = ?
    """, (
        return_date.strftime("%Y-%m-%d"),
        late_fee,
        loan_id
    ))

    cursor.execute("""
        UPDATE Books
        SET available_copies = available_copies + 1
        WHERE id = ?
    """, (book_id,))

    cursor.execute("""
        UPDATE Customers
        SET balance = balance + ?
        WHERE id = ?
    """, (late_fee, customer_id))

    conn.commit()
    conn.close()

    messagebox.showinfo("Return Complete", f"Book returned successfully.\nLate Fee: £{late_fee}")
    entry_loan_id.delete(0, tk.END)
    load_books()
    load_loans()
    load_customers()


def simulate_overdue():
    loan_id = entry_loan_id.get().strip()

    if not loan_id:
        messagebox.showerror("Error", "Enter Loan ID to simulate overdue")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    past_date = (datetime.now() - timedelta(days=14)).strftime("%Y-%m-%d")

    cursor.execute("""
        UPDATE Loans
        SET due_date = ?
        WHERE id = ?
    """, (past_date, loan_id))

    if cursor.rowcount == 0:
        messagebox.showerror("Error", "Loan not found")
    else:
        messagebox.showinfo("Success", "Loan is now overdue for testing")

    conn.commit()
    conn.close()

    load_loans()


def add_customer():
    name = entry_customer_name.get().strip()
    email = entry_customer_email.get().strip()

    if not name:
        messagebox.showerror("Error", "Enter name")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO Customers (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        messagebox.showinfo("Success", "Customer added successfully")
        entry_customer_name.delete(0, tk.END)
        entry_customer_email.delete(0, tk.END)
    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Email already exists")
    finally:
        conn.close()

    load_customers()


# ---------------- UI HELPERS ----------------

def create_card(parent, title):
    card = tk.Frame(parent, bg=CARD_COLOR, bd=0, highlightthickness=0)
    card.pack(fill="both", expand=True, padx=16, pady=16)

    title_label = tk.Label(
        card,
        text=title,
        font=("Segoe UI", 16, "bold"),
        bg=CARD_COLOR,
        fg=TEXT_COLOR
    )
    title_label.pack(anchor="w", padx=16, pady=(16, 8))

    return card


def create_blue_button(parent, text, command):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=PRIMARY_BLUE,
        fg="white",
        activebackground=PRIMARY_BLUE_HOVER,
        activeforeground="white",
        relief="flat",
        bd=0,
        font=("Segoe UI", 10, "bold"),
        padx=10,
        pady=8,
        cursor="hand2"
    )


def configure_treeview_style():
    style = ttk.Style()
    style.theme_use("default")

    style.configure(
        "Treeview",
        background="white",
        foreground=TEXT_COLOR,
        rowheight=28,
        fieldbackground="white",
        borderwidth=0,
        font=("Segoe UI", 10)
    )

    style.configure(
        "Treeview.Heading",
        background=PRIMARY_BLUE,
        foreground="white",
        relief="flat",
        font=("Segoe UI", 10, "bold")
    )

    style.map(
        "Treeview.Heading",
        background=[("active", PRIMARY_BLUE_HOVER)]
    )

    style.configure("TNotebook", background=BG_COLOR, borderwidth=0)
    style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(16, 8))
    style.map("TNotebook.Tab", background=[("selected", "white")])


# ---------------- APP SETUP ----------------

initialize_database()

root = tk.Tk()
root.title("Loan Management Prototype")
root.geometry("1100x700")
root.configure(bg=BG_COLOR)

configure_treeview_style()

header = tk.Frame(root, bg=BG_COLOR)
header.pack(fill="x", padx=16, pady=(16, 0))

tk.Label(
    header,
    text="Loan Management Prototype",
    font=("Segoe UI", 20, "bold"),
    bg=BG_COLOR,
    fg=TEXT_COLOR
).pack(anchor="w")

tk.Label(
    header,
    text="Styled to match the Library Dashboard theme",
    font=("Segoe UI", 10),
    bg=BG_COLOR,
    fg="#6b7280"
).pack(anchor="w", pady=(4, 0))

notebook = ttk.Notebook(root)
notebook.pack(expand=True, fill="both", padx=16, pady=16)


# ---------------- BOOKS TAB ----------------

frame_books = tk.Frame(notebook, bg=BG_COLOR)
notebook.add(frame_books, text="Books")

books_card = create_card(frame_books, "Books")

books_table_frame = tk.Frame(books_card, bg=CARD_COLOR)
books_table_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

tree_books = ttk.Treeview(books_table_frame, columns=("ID", "Title", "Available"), show="headings")
tree_books.heading("ID", text="ID")
tree_books.heading("Title", text="Title")
tree_books.heading("Available", text="Available")
tree_books.column("ID", width=80, anchor="center")
tree_books.column("Title", width=550, anchor="w")
tree_books.column("Available", width=120, anchor="center")

books_scroll = ttk.Scrollbar(books_table_frame, orient="vertical", command=tree_books.yview)
tree_books.configure(yscrollcommand=books_scroll.set)
tree_books.pack(side="left", fill="both", expand=True)
books_scroll.pack(side="right", fill="y")


# ---------------- CUSTOMERS TAB ----------------

frame_customers = tk.Frame(notebook, bg=BG_COLOR)
notebook.add(frame_customers, text="Customers")

customers_card = create_card(frame_customers, "Customers")

customers_top = tk.Frame(customers_card, bg=CARD_COLOR)
customers_top.pack(fill="x", padx=16, pady=(0, 12))

form_frame = tk.Frame(customers_top, bg=CARD_COLOR)
form_frame.pack(fill="x")

tk.Label(form_frame, text="Customer Name", font=("Segoe UI", 10), bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=0, column=0, sticky="w", padx=(0, 12), pady=(0, 4))
entry_customer_name = tk.Entry(form_frame, font=("Segoe UI", 10), relief="solid", bd=1)
entry_customer_name.grid(row=1, column=0, sticky="ew", padx=(0, 12), pady=(0, 10))

tk.Label(form_frame, text="Email", font=("Segoe UI", 10), bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=0, column=1, sticky="w", padx=(0, 12), pady=(0, 4))
entry_customer_email = tk.Entry(form_frame, font=("Segoe UI", 10), relief="solid", bd=1)
entry_customer_email.grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=(0, 10))

form_frame.columnconfigure(0, weight=1)
form_frame.columnconfigure(1, weight=1)

create_blue_button(customers_top, "Add Customer", add_customer).pack(anchor="w", pady=(0, 8))

customers_table_frame = tk.Frame(customers_card, bg=CARD_COLOR)
customers_table_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

tree_customers = ttk.Treeview(customers_table_frame, columns=("ID", "Name", "Balance"), show="headings")
tree_customers.heading("ID", text="ID")
tree_customers.heading("Name", text="Name")
tree_customers.heading("Balance", text="Balance")
tree_customers.column("ID", width=80, anchor="center")
tree_customers.column("Name", width=300, anchor="w")
tree_customers.column("Balance", width=140, anchor="center")

customers_scroll = ttk.Scrollbar(customers_table_frame, orient="vertical", command=tree_customers.yview)
tree_customers.configure(yscrollcommand=customers_scroll.set)
tree_customers.pack(side="left", fill="both", expand=True)
customers_scroll.pack(side="right", fill="y")


# ---------------- LOANS TAB ----------------

frame_loans = tk.Frame(notebook, bg=BG_COLOR)
notebook.add(frame_loans, text="Loans")

loans_card = create_card(frame_loans, "Loans")

loans_controls = tk.Frame(loans_card, bg=CARD_COLOR)
loans_controls.pack(fill="x", padx=16, pady=(0, 12))

left_form = tk.Frame(loans_controls, bg=CARD_COLOR)
left_form.pack(fill="x")

tk.Label(left_form, text="Book ID", font=("Segoe UI", 10), bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=0, column=0, sticky="w", padx=(0, 12), pady=(0, 4))
entry_book_id = tk.Entry(left_form, font=("Segoe UI", 10), relief="solid", bd=1)
entry_book_id.grid(row=1, column=0, sticky="ew", padx=(0, 12), pady=(0, 10))

tk.Label(left_form, text="Customer ID", font=("Segoe UI", 10), bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=0, column=1, sticky="w", padx=(0, 12), pady=(0, 4))
entry_customer_id = tk.Entry(left_form, font=("Segoe UI", 10), relief="solid", bd=1)
entry_customer_id.grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=(0, 10))

tk.Label(left_form, text="Loan ID (Return / Overdue Test)", font=("Segoe UI", 10), bg=CARD_COLOR, fg=TEXT_COLOR).grid(row=0, column=2, sticky="w", padx=(0, 12), pady=(0, 4))
entry_loan_id = tk.Entry(left_form, font=("Segoe UI", 10), relief="solid", bd=1)
entry_loan_id.grid(row=1, column=2, sticky="ew", padx=(0, 12), pady=(0, 10))

left_form.columnconfigure(0, weight=1)
left_form.columnconfigure(1, weight=1)
left_form.columnconfigure(2, weight=1)

buttons_frame = tk.Frame(loans_controls, bg=CARD_COLOR)
buttons_frame.pack(fill="x", pady=(4, 8))

create_blue_button(buttons_frame, "Checkout Book", checkout_book).pack(side="left", padx=(0, 8))
create_blue_button(buttons_frame, "Return Book", return_book).pack(side="left", padx=(0, 8))

simulate_btn = tk.Button(
    buttons_frame,
    text="Simulate Overdue",
    command=simulate_overdue,
    bg="white",
    fg=PRIMARY_BLUE,
    activebackground="#eef2ff",
    activeforeground=PRIMARY_BLUE,
    relief="solid",
    bd=1,
    font=("Segoe UI", 10, "bold"),
    padx=10,
    pady=8,
    cursor="hand2"
)
simulate_btn.pack(side="left")

loans_table_frame = tk.Frame(loans_card, bg=CARD_COLOR)
loans_table_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

tree_loans = ttk.Treeview(loans_table_frame, columns=("Loan ID", "Book", "Customer", "Due Date"), show="headings")
tree_loans.heading("Loan ID", text="Loan ID")
tree_loans.heading("Book", text="Book")
tree_loans.heading("Customer", text="Customer")
tree_loans.heading("Due Date", text="Due Date")
tree_loans.column("Loan ID", width=90, anchor="center")
tree_loans.column("Book", width=320, anchor="w")
tree_loans.column("Customer", width=220, anchor="w")
tree_loans.column("Due Date", width=140, anchor="center")

loans_scroll = ttk.Scrollbar(loans_table_frame, orient="vertical", command=tree_loans.yview)
tree_loans.configure(yscrollcommand=loans_scroll.set)
tree_loans.pack(side="left", fill="both", expand=True)
loans_scroll.pack(side="right", fill="y")

tree_loans.tag_configure("overdue", background="#fca5a5", foreground="black")


load_books()
load_customers()
load_loans()

root.mainloop()