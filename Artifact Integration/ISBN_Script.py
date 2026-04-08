# ISBN_Script.py
import sqlite3 as sql
import requests as rq
from datetime import datetime, timedelta  # Fixed: Added timedelta


def fetch_book_data(isbn):
    """
    Fetch book data from Open Library by ISBN
    Returns formatted book data or None if not found
    """
    try:
        # Clean ISBN (remove hyphens and spaces)
        clean_isbn = isbn.replace('-', '').replace(' ', '')

        # Get main book data
        url = f"https://openlibrary.org/isbn/{clean_isbn}.json"
        res = rq.get(url)

        if res.status_code != 200:
            return None

        data = res.json()

        # Combine title + subtitle
        title = data.get("title", "")
        subtitle = data.get("subtitle", "")

        if subtitle and subtitle.lower() not in title.lower():
            full_title = f"{title}: {subtitle}"
        else:
            full_title = title

        # Get authors (handle multiple authors)
        authors = []
        for author_ref in data.get("authors", []):
            key = author_ref.get("key")
            if key:
                author_data = rq.get(f"https://openlibrary.org{key}.json").json()
                author_name = author_data.get("name", "Unknown Author")
                authors.append(author_name)

        # If no authors found, try alternate location
        if not authors and "by_statement" in data:
            authors = [data["by_statement"]]

        return {
            "title": full_title,
            "author": ", ".join(authors) if authors else "Unknown Author",
            "isbn": clean_isbn
        }

    except Exception as e:
        print(f"Error fetching ISBN {isbn}: {e}")
        return None


def insert_or_update_book(conn, book_data, copies=1):
    """
    Insert new book or update copies if exists
    Returns the book ID
    """
    cursor = conn.cursor()

    # Check if book exists
    cursor.execute("""
                   SELECT ID, total_copies, available_copies
                   FROM Books
                   WHERE ISBN = ?
                   """, (book_data["isbn"],))

    result = cursor.fetchone()

    if result:
        # Update existing book
        book_id, total_copies, available_copies = result
        cursor.execute("""
                       UPDATE Books
                       SET total_copies     = total_copies + ?,
                           available_copies = available_copies + ?
                       WHERE ISBN = ?
                       """, (copies, copies, book_data["isbn"]))
        print(f"Updated existing book (ID: {book_id}) with {copies} more copies")

    else:
        # Insert new book
        cursor.execute("""
                       INSERT INTO Books (Title, Author, ISBN, total_copies, available_copies)
                       VALUES (?, ?, ?, ?, ?)
                       """, (
                           book_data["title"],
                           book_data["author"],
                           book_data["isbn"],
                           copies,
                           copies
                       ))
        book_id = cursor.lastrowid
        print(f"Added new book (ID: {book_id})")

    conn.commit()
    return book_id


def add_book_by_isbn(db_path, isbn, copies=1):
    """
    Main function to add a book by ISBN
    Returns book_id if successful, None if failed
    """
    conn = None
    try:
        conn = sql.connect(db_path)
        book_data = fetch_book_data(isbn)

        if not book_data:
            print(f"Book not found for ISBN: {isbn}")
            return None

        book_id = insert_or_update_book(conn, book_data, copies)
        return {"book_id": book_id, "book_data": book_data}

    except sql.Error as e:
        print(f"Database error: {e}")
        return None
    finally:
        if conn:
            conn.close()


# Database connection helper for your teammate's code
def get_db_connection(db_path="library.db"):
    """Returns a database connection"""
    return sql.connect(db_path)


# Functions to support the library operations
def get_all_books(db_path):
    """Get all books for display in the GUI"""
    conn = sql.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
                   SELECT ID, Title, Author, ISBN, total_copies, available_copies
                   FROM Books
                   ORDER BY ID
                   """)

    books = []
    for row in cursor.fetchall():
        books.append({
            "id": row[0],
            "title": row[1],
            "author": row[2],
            "isbn": row[3],
            "total_copies": row[4],
            "available_copies": row[5],
            "available": row[5] > 0  # Derived field for compatibility
        })

    conn.close()
    return books


def checkout_book(db_path, book_id, customer_username, due_days=14):
    """
    Checkout a book to a customer
    Returns success/failure and message
    """
    conn = sql.connect(db_path)
    cursor = conn.cursor()

    try:
        # Check if book is available
        cursor.execute("""
                       SELECT available_copies
                       FROM Books
                       WHERE ID = ?
                       """, (book_id,))

        result = cursor.fetchone()
        if not result:
            return False, "Book not found"

        available_copies = result[0]
        if available_copies <= 0:
            return False, "No copies available"

        # Get customer ID from username
        cursor.execute("SELECT ID FROM Customers WHERE Username = ?", (customer_username,))
        customer = cursor.fetchone()
        if not customer:
            return False, "Customer not found"

        customer_id = customer[0]

        # Calculate dates
        checkout_date = datetime.now().strftime("%Y-%m-%d")
        due_date = (datetime.now() + timedelta(days=due_days)).strftime("%Y-%m-%d")  # timedelta is now defined

        # Create loan record
        cursor.execute("""
                       INSERT INTO Loans (Book_ID, Customer_ID, Checkout_Date, Due_Date, Status)
                       VALUES (?, ?, ?, ?, 1)
                       """, (book_id, customer_id, checkout_date, due_date))

        # Update available copies
        cursor.execute("""
                       UPDATE Books
                       SET available_copies = available_copies - 1
                       WHERE ID = ?
                       """, (book_id,))

        conn.commit()
        return True, f"Checked out successfully. Due: {due_date}"

    except Exception as e:
        conn.rollback()
        return False, f"Error: {str(e)}"
    finally:
        conn.close()


def return_book(db_path, book_id):
    """
    Return a book and calculate any late fees
    Returns success/failure and message
    """
    conn = sql.connect(db_path)
    cursor = conn.cursor()

    try:
        # Find active loan for this book
        cursor.execute("""
                       SELECT Loan_Reference_ID, Customer_ID, Due_Date
                       FROM Loans
                       WHERE Book_ID = ?
                         AND Status = 1
                       ORDER BY Checkout_Date DESC LIMIT 1
                       """, (book_id,))

        loan = cursor.fetchone()
        if not loan:
            return False, "No active loan found for this book"

        loan_id, customer_id, due_date_str = loan

        # Calculate late fees
        return_date = datetime.now()
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
        days_late = (return_date - due_date).days
        late_fee = max(0, days_late * 2)  # $2 per day late

        # Update loan record
        cursor.execute("""
                       UPDATE Loans
                       SET Return_Date = ?,
                           Late_Fees   = ?,
                           Status      = 0
                       WHERE Loan_Reference_ID = ?
                       """, (return_date.strftime("%Y-%m-%d"), late_fee, loan_id))

        # Update book availability
        cursor.execute("""
                       UPDATE Books
                       SET available_copies = available_copies + 1
                       WHERE ID = ?
                       """, (book_id,))

        # Update customer balance if late fee
        if late_fee > 0:
            cursor.execute("""
                           UPDATE Customers
                           SET Outstanding_Balance = Outstanding_Balance + ?
                           WHERE ID = ?
                           """, (late_fee, customer_id))

        conn.commit()

        if late_fee > 0:
            return True, f"Book returned. Late fee: ${late_fee}"
        else:
            return True, "Book returned on time!"

    except Exception as e:
        conn.rollback()
        return False, f"Error: {str(e)}"
    finally:
        conn.close()


# For testing the module independently
if __name__ == "__main__":
    # Test the ISBN functions
    test_isbn = "9780451524935"  # 1984 by George Orwell
    result = add_book_by_isbn("library.db", test_isbn, copies=3)

    if result:
        print(f"Success! Book ID: {result['book_id']}")
        print(f"Title: {result['book_data']['title']}")
        print(f"Author: {result['book_data']['author']}")

    # Test getting all books
    books = get_all_books("library.db")
    print(f"\nTotal books in database: {len(books)}")
    for book in books[:3]:  # Show first 3
        print(f"ID: {book['id']}, Title: {book['title']}, Available: {book['available_copies']}/{book['total_copies']}")