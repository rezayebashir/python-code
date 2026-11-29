import sqlite3

# Connect to database (creates 'library.db' automatically)
conn = sqlite3.connect("library.db")
cur = conn.cursor()

# Create 2 simple tables: Books and Borrowed
cur.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    available INTEGER DEFAULT 1
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS borrowed (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    student_name TEXT
)
""")
conn.commit()

# Simple Menu Loop
while True:
    print("\n--- SIMPLE LIBRARY ---")
    print("1. Add Book")
    print("2. View All Books")
    print("3. Borrow Book")
    print("4. Return Book")
    print("5. Exit")

    choice = input("Choose (1-5): ")

    if choice == "1":
        title = input("Enter book title: ")
        cur.execute("INSERT INTO books (title) VALUES (?)", (title,))
        conn.commit()
        print("✅ Book added!")

    elif choice == "2":
        cur.execute("SELECT id, title, available FROM books")
        print("\nID | Title | Status")
        for row in cur.fetchall():
            status = "Available" if row == 1 else "Borrowed"
            print(f"{row} | {row} | {status}")

    elif choice == "3":
        book_id = input("Enter Book ID to borrow: ")
        student = input("Enter Student Name: ")
        cur.execute("SELECT available FROM books WHERE id = ?", (book_id,))
        book = cur.fetchone()
        if book and book == 1:
            cur.execute(
                "INSERT INTO borrowed (book_id, student_name) VALUES (?, ?)",
                (book_id, student),
            )
            cur.execute(
                "UPDATE books SET available = 0 WHERE id = ?", (book_id,)
            )
            conn.commit()
            print("✅ Book borrowed!")
        else:
            print("❌ Book not available!")

    elif choice == "4":
        book_id = input("Enter Book ID to return: ")
        cur.execute("UPDATE books SET available = 1 WHERE id = ?", (book_id,))
        cur.execute("DELETE FROM borrowed WHERE book_id = ?", (book_id,))
        conn.commit()
        print("✅ Book returned!")

    elif choice == "5":
        break

conn.close()
