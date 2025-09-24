from flask import Flask, render_template, request
import sqlite3, threading

app = Flask(__name__)
lock = threading.Lock()

def get_db():
    conn = sqlite3.connect("app.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    conn = get_db()
    movies = conn.execute("SELECT * FROM movies").fetchall()
    return render_template("index.html", movies=movies)

@app.route("/theater/<int:movie_id>")
def theater(movie_id):
    conn = get_db()
    movie = conn.execute("SELECT * FROM movies WHERE id=?", (movie_id,)).fetchone()
    theaters = conn.execute("SELECT * FROM theaters").fetchall()
    return render_template("theaters.html", movie=movie, theaters=theaters)

@app.route("/book/<int:movie_id>/<int:theater_id>", methods=["GET","POST"])
def book(movie_id, theater_id):
    conn = get_db()
    movie = conn.execute("SELECT * FROM movies WHERE id=?", (movie_id,)).fetchone()
    theater = conn.execute("SELECT * FROM theaters WHERE id=?", (theater_id,)).fetchone()
    seats = conn.execute("SELECT * FROM seats WHERE theater_id=?", (theater_id,)).fetchall()

    if request.method == "POST":
        selected = request.form.getlist("seats")
        with lock:
            for sid in selected:
                seat = conn.execute("SELECT * FROM seats WHERE id=? AND booked=0", (sid,)).fetchone()
                if seat:
                    conn.execute("UPDATE seats SET booked=1 WHERE id=?", (sid,))
            conn.commit()
        return render_template("confirmation.html", movie=movie, theater=theater, seats=selected)
    return render_template("booking.html", movie=movie, theater=theater, seats=seats)

if __name__ == "__main__":
    app.run()
