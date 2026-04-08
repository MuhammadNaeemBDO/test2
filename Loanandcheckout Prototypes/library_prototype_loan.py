import sqlite3
from datetime import datetime, timedelta
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

DB_NAME = "prototype_library5.db"
LATE_FEE_PER_DAY = 1
MAX_ALLOWED_BALANCE = 10


# Prototype Database tables for Loan system

# Creates tables for Books and Loan records if they
# do not already exist. Also inserts sample books.

def initialize_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()


# Books table stores library inventory information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            total_copies INTEGER NOT NULL,
            available_copies INTEGER NOT NULL
        )
    """)


# Loans table tracks borrowing transactions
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

# Customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            balance REAL DEFAULT 0
        )
    """)

# Inserting sample books 
    cursor.execute("SELECT COUNT(*) FROM Books")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO Books (title, author, total_copies, available_copies) VALUES ('Python Basics', 'John Doe', 3, 3)")
        cursor.execute("INSERT INTO Books (title, author, total_copies, available_copies) VALUES ('Database Systems', 'Jane Smith', 2, 2)")
        cursor.execute("INSERT INTO Books (title, author, total_copies, available_copies) VALUES ('AI Fundamentals', 'Alan Turing', 1, 1)")

    conn.commit()
    conn.close()


# loading books & tables
# Retrieves book data from database and displays it in the Treeview table.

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


# checkout function for books

# Handles borrowing process:
# - Validates input
# - Checks book availability
# - Creates loan record
# - Updates inventory count
#

def checkout_book():
    book_id = entry_book_id.get()
    customer_id = entry_customer_id.get()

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

    messagebox.showinfo("Success", f"Due Date: {due_date.strftime('%Y-%m-%d')}")
    load_books()
    load_loans()


    # return Books
def return_book():
    loan_id = entry_loan_id.get()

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

    messagebox.showinfo("Return Complete", f"Late Fee: £{late_fee}")
    load_books()
    load_loans()
    load_customers()
 


def simulate_overdue(): # SIMULATES OVERDUE LOANS FOR THE SYSTEM
    loan_id = entry_loan_id.get()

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






























# Add Customer
def add_customer():
    name = entry_customer_name.get()
    email = entry_customer_email.get()

    if not name:
        messagebox.showerror("Error", "Enter name")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO Customers (name, email) VALUES (?, ?)", (name, email))
    conn.commit()
    conn.close()
    load_customers()


# Tkinter UI for loan managment prototype #

initialize_database()

root = tk.Tk()
root.title("Loan Management Prototype")
root.geometry("900x600")

notebook = ttk.Notebook(root)
notebook.pack(expand=True, fill="both")


#book tabs
frame_books = tk.Frame(notebook)
notebook.add(frame_books, text="Books")

tree_books = ttk.Treeview(frame_books, columns=("ID", "Title", "Available"), show="headings")
tree_books.heading("ID", text="ID")
tree_books.heading("Title", text="Title")
tree_books.heading("Available", text="Available")
tree_books.pack()

# Customer tabs
frame_customers = tk.Frame(notebook)
notebook.add(frame_customers, text="Customers")

tree_customers = ttk.Treeview(frame_customers, columns=("ID", "Name", "Balance"), show="headings")
tree_customers.heading("ID", text="ID")
tree_customers.heading("Name", text="Name")
tree_customers.heading("Balance", text="Balance")
tree_customers.pack()

tk.Label(frame_customers, text="Customer Name").pack()
entry_customer_name = tk.Entry(frame_customers)
entry_customer_name.pack()

tk.Label(frame_customers, text="Email").pack()
entry_customer_email = tk.Entry(frame_customers)
entry_customer_email.pack()

tk.Button(frame_customers, text="Add Customer", command=add_customer).pack()

#LOAN TAB SECTION 
frame_loans = tk.Frame(notebook)
notebook.add(frame_loans, text="Loans")

tree_loans = ttk.Treeview(frame_loans, columns=("Loan ID", "Book", "Customer", "Due Date"), show="headings")
tree_loans.heading("Loan ID", text="Loan ID")
tree_loans.heading("Book", text="Book")
tree_loans.heading("Customer", text="Customer")
tree_loans.heading("Due Date", text="Due Date")
tree_loans.pack()

tree_loans.tag_configure("overdue", background="red") # red colour to highlights overdue books 






tk.Label(frame_loans, text="Book ID").pack()
entry_book_id = tk.Entry(frame_loans)
entry_book_id.pack()

tk.Label(frame_loans, text="Customer ID").pack()
entry_customer_id = tk.Entry(frame_loans)
entry_customer_id.pack()

tk.Button(frame_loans, text="Checkout Book", bg="green", fg="white", command=checkout_book).pack()

tk.Label(frame_loans, text="Loan ID (Return)").pack()
entry_loan_id = tk.Entry(frame_loans)
entry_loan_id.pack()

tk.Button(frame_loans, text="Return Book", bg="blue", fg="white", command=return_book).pack()
tk.Button(frame_loans, text="Simulate Overdue (Testing)", bg="orange", command=simulate_overdue).pack()

load_books()
load_customers()
load_loans()

root.mainloop()





#Check list

# TODO: stronger input validation
# - Check numeric Book ID
# - Remove the  whitespace
# - Validate borrower name format

# TODO: MUST ADD Loan History Viewer Table
# - Display:
#   Borrower Name
#   Book Title
#   Checkout Date
#   Due Date
#   Return Date
#   Late Fee

# TODO: Fix loan return logic
# - Consider using Loan ID instead of Book ID
# - Prevent errors when multiple loans exist for same book

# TODO: Add database exception handling
# - Wrap SQLite operations in try-except blocks

# TODO:  search functionality
# - Search for books by title or borrower name

# TODO book management module
# - Add new books
# - Delete books
# - Update inventory copies

# TODO: Make late fee system configurable
# Example:
# LATE_FEE_PER_DAY = 1

# TODO: Improve UI layout
# - Add scrollbar to tables
# - Maybe Use Frame-based structure instead of pack() only

# TODO: Add authentication system (if project scope allows)
# - Login system for staff access

# TODO: Add reporting features
# - Export loan records as PDF 
# - Display statistics charts