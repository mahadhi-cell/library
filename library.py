"""Smart Library Management System - compact version
Connects Python to MySQL (library_db) using mysql.connector.
Run library_db_setup.sql first, then update DB_CONFIG below.
"""

import mysql.connector as mysql
from mysql.connector import Error

DB_CONFIG = {"host": "127.0.0.1", "user": "root", "password": "mysql@04_07_03", "database": "library_db"}


def run(query, params=None, fetch=False, commit=False):
    """One reusable function for all DB calls: connect, execute, close."""
    try:
        conn = mysql.connect(**DB_CONFIG)
        cur = conn.cursor()
        cur.execute(query, params or ())
        data = cur.fetchall() if fetch else None
        if commit:
            conn.commit()
        return data
    except Error as e:
        print(f"[DB Error] {e}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cur.close(); conn.close()


def view_books():
    for r in run("SELECT * FROM Books ORDER BY title", fetch=True):
        print(r)


def add_book():
    t, a, c = input("Title: "), input("Author: "), input("Category: ")
    n = int(input("Copies: "))
    run("INSERT INTO Books (title,author,category,total_copies,available_copies) VALUES (%s,%s,%s,%s,%s)",
        (t, a, c, n, n), commit=True)
    print("Book added.")


def search_book():
    k = f"%{input('Keyword: ')}%"
    rows = run("SELECT * FROM Books WHERE title LIKE %s OR author LIKE %s OR category LIKE %s", (k, k, k), fetch=True)
    for r in rows or []:
        print(r)


def borrow_book():
    b, m = int(input("Book ID: ")), int(input("Member ID: "))
    stock = run("SELECT available_copies FROM Books WHERE book_id=%s", (b,), fetch=True)
    if not stock or stock[0][0] <= 0:
        print("Not available."); return
    run("INSERT INTO BorrowedBooks (book_id,member_id,borrow_date) VALUES (%s,%s,CURDATE())", (b, m), commit=True)
    run("UPDATE Books SET available_copies=available_copies-1 WHERE book_id=%s", (b,), commit=True)
    print("Borrowed.")


def return_book():
    bid = int(input("Borrow ID: "))
    row = run("SELECT book_id FROM BorrowedBooks WHERE borrow_id=%s AND return_date IS NULL", (bid,), fetch=True)
    if not row:
        print("Invalid or already returned."); return
    run("UPDATE BorrowedBooks SET return_date=CURDATE() WHERE borrow_id=%s", (bid,), commit=True)
    run("UPDATE Books SET available_copies=available_copies+1 WHERE book_id=%s", (row[0][0],), commit=True)
    print("Returned.")


def update_book():
    bid = int(input("Book ID: "))
    field = input("Field (title/author/category/total_copies): ")
    if field not in ("title", "author", "category", "total_copies"):
        print("Invalid field."); return
    val = input("New value: ")
    run(f"UPDATE Books SET {field}=%s WHERE book_id=%s", (val, bid), commit=True)
    print("Updated.")


def delete_book():
    run("DELETE FROM Books WHERE book_id=%s", (int(input("Book ID: ")),), commit=True)
    print("Deleted.")


def view_members():
    for r in run("SELECT * FROM Members ORDER BY name", fetch=True):
        print(r)


def report():
    print("Books/Copies:", run("SELECT COUNT(*),SUM(total_copies) FROM Books", fetch=True)[0])
    print("Members:", run("SELECT COUNT(*) FROM Members", fetch=True)[0][0])
    print("Top category:", run("""SELECT b.category,COUNT(*) c FROM BorrowedBooks bb
        JOIN Books b ON bb.book_id=b.book_id GROUP BY b.category ORDER BY c DESC LIMIT 1""", fetch=True))
    print("Zero-copy books:", run("SELECT COUNT(*) FROM Books WHERE available_copies=0", fetch=True)[0][0])
    print("Borrows per member:")
    for r in run("""SELECT m.name,COUNT(bb.borrow_id) FROM Members m
        LEFT JOIN BorrowedBooks bb ON m.member_id=bb.member_id GROUP BY m.name ORDER BY 2 DESC""", fetch=True):
        print(" ", r)
    print("Top 5 borrowed books:")
    for r in run("""SELECT b.title,COUNT(*) c FROM BorrowedBooks bb
        JOIN Books b ON bb.book_id=b.book_id GROUP BY b.title ORDER BY c DESC LIMIT 5""", fetch=True):
        print(" ", r)


MENU = {"1": view_books, "2": add_book, "3": search_book, "4": borrow_book, "5": return_book,
        "6": update_book, "7": delete_book, "8": view_members, "9": report}

while True:
    print("\n1.View 2.Add 3.Search 4.Borrow 5.Return 6.Update 7.Delete 8.Members 9.Report 10.Exit")
    choice = input("Choice: ").strip()
    if choice == "10":
        print("Goodbye!"); break
    try:
        MENU[choice]() if choice in MENU else print("Invalid choice.")
    except ValueError:
        print("Enter valid numbers.")