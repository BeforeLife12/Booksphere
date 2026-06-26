from flask import Flask, render_template, request, redirect,flash
import sqlite3
from datetime import date, timedelta
from flask import send_from_directory

app = Flask(__name__)
app.secret_key = "library123"

# Database

def init_db():
    conn = sqlite3.connect('library.db')
    c = conn.cursor()

    c.execute('''
    CREATE TABLE IF NOT EXISTS books(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_name TEXT,
        author TEXT,
        status TEXT
    )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS issued_books(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT,
        class_name TEXT,
        section TEXT,
        book_name TEXT,
        issue_date TEXT,
        due_date TEXT
    )
    ''')

    c.execute("SELECT COUNT(*) FROM books")

    if c.fetchone()[0] == 0:

        books = [
            ("The Adventures of Sherlock Homes","Arthur Conan Doyle","Available"),
            ("The Alchemist","Paulo Coelho","Available"),
            ("Wings of Fire","A.P.J Abdul Kalam","Available"),
            ("Rich Dad Poor Dad","Robert Kiyosaki","Available"),
            ("Atomic Habits","James Clear","Available")
        ]

        c.executemany(
            "INSERT INTO books(book_name,author,status) VALUES(?,?,?)",
            books
        )

    conn.commit()
    conn.close()

init_db()

# Home Page

@app.route('/')
def home():

    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM books")
    total_books = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM books WHERE status='Available'")
    available_books = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM issued_books")
    issued_books = c.fetchone()[0]

    conn.close()

    return render_template(
        "home.html",
        total_books=total_books,
        available_books=available_books,
        issued_books=issued_books
    )

# -----------------------
# Books Page
# -----------------------

@app.route('/books')
def books():

    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    c.execute("SELECT * FROM books")
    books = c.fetchall()

    conn.close()

    return render_template("books.html", books=books)

# -----------------------
# Issue Book
# -----------------------

@app.route('/issue', methods=["GET","POST"])
@app.route('/issue', methods=["GET","POST"])
@app.route('/issue', methods=["GET","POST"])
def issue():

    if request.method == "POST":

        student = request.form['student']
        class_name = request.form['class']
        section = request.form['section']
        book = request.form['book']

        conn = sqlite3.connect("library.db")
        c = conn.cursor()

        # Check whether the selected book is already issued
        book_status = c.execute(
            "SELECT status FROM books WHERE book_name=?",
            (book,)
        ).fetchone()

        if book_status and book_status[0] == "Issued":

            due = c.execute(
                "SELECT due_date FROM issued_books WHERE book_name=?",
                (book,)
            ).fetchone()

            flash(
                f"The book '{book}' is already issued.<br>"
                f"Please wait until <b>{due[0]}</b> to issue the book.<br><br>"
                f"You may use the PDF version of this book.",
                "danger"
            )

            conn.close()

            return redirect("/issue")

        issue_date = date.today()
        due_date = issue_date + timedelta(days=7)

        c.execute(
            '''
            INSERT INTO issued_books
            (student_name,class_name,section,
            book_name,issue_date,due_date)
            VALUES(?,?,?,?,?,?)
            ''',
            (
                student,
                class_name,
                section,
                book,
                str(issue_date),
                str(due_date)
            )
        )

        c.execute(
            "UPDATE books SET status='Issued' WHERE book_name=?",
            (book,)
        )

        conn.commit()
        conn.close()

        flash(
            "📚 Book Issued Successfully!",
            "success"
        )

        return redirect("/records")

    return render_template("issue.html")

# -----------------------
# Records Page
# -----------------------

@app.route('/records')
def records():

    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    c.execute("SELECT * FROM issued_books")
    data = c.fetchall()

    conn.close()

    return render_template("records.html", records=data)

# -----------------------
# Digital Library
# -----------------------

@app.route('/digital')
def digital():
    return render_template("digital.html")

# Clear Record

@app.route('/clear/<int:id>')
def clear_record(id):

    conn = sqlite3.connect("library.db")
    c = conn.cursor()

    # Find the book name before deleting
    c.execute(
        "SELECT book_name FROM issued_books WHERE id=?",
        (id,)
    )

    record = c.fetchone()

    if record:

        book_name = record[0]

        # Make the book available again
        c.execute(
            "UPDATE books SET status='Available' WHERE book_name=?",
            (book_name,)
        )

        # Delete the issued record
        c.execute(
            "DELETE FROM issued_books WHERE id=?",
            (id,)
        )

    conn.commit()
    conn.close()

    return redirect('/records')

if __name__ == "__main__":
    app.run(debug=True)

