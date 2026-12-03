import os
import sqlite3
from flask import Flask, request, redirect, url_for, render_template_string

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    import psycopg

app = Flask(__name__)

HTML_SABLON = """
<!doctype html>
<html lang="hu">
<head>
  <meta charset="utf-8">
  <title>Egyszerű Üzenőfal</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 640px; margin: 40px auto; padding: 0 16px; }
    input, textarea { width: 100%; padding: 8px; margin: 6px 0 12px; box-sizing: border-box; }
    button { padding: 10px 18px; cursor: pointer; }
    .uzenet { border: 1px solid #ddd; border-radius: 6px; padding: 12px; margin-bottom: 10px; }
    .nev { font-weight: bold; margin-bottom: 4px; }
  </style>
</head>
<body>
  <h1>Üzenőfal</h1>

  <form method="post" action="/kuld">
    <label for="nev">Név</label>
    <input id="nev" name="nev" type="text" maxlength="40" required placeholder="Pl. Misi">

    <label for="szoveg">Üzenet</label>
    <textarea id="szoveg" name="szoveg" rows="3" maxlength="300" required placeholder="Írj ide valamit..."></textarea>

    <button type="submit">Küldés</button>
  </form>

  <hr>

  {% for u in uzenetek %}
    <div class="uzenet">
      <div class="nev">{{ u.nev }}</div>
      <div>{{ u.szoveg }}</div>
    </div>
  {% endfor %}
</body>
</html>
"""

def init_db():
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS uzenetek (
                        id SERIAL PRIMARY KEY,
                        nev TEXT NOT NULL,
                        szoveg TEXT NOT NULL
                    )
                """)
            conn.commit()
    else:
        with sqlite3.connect("helyi.db") as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS uzenetek (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nev TEXT NOT NULL,
                    szoveg TEXT NOT NULL
                )
            """)
            conn.commit()

def get_uzenetek():
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT nev, szoveg FROM uzenetek ORDER BY id DESC")
                rows = cur.fetchall()
        return [{"nev": r[0], "szoveg": r[1]} for r in rows]
    else:
        with sqlite3.connect("helyi.db") as conn:
            rows = conn.execute("SELECT nev, szoveg FROM uzenetek ORDER BY id DESC").fetchall()
        return [{"nev": r[0], "szoveg": r[1]} for r in rows]

def add_uzenet(nev, szoveg):
    if DATABASE_URL:
        with psycopg.connect(DATABASE_URL) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO uzenetek (nev, szoveg) VALUES (%s, %s)",
                    (nev, szoveg)
                )
            conn.commit()
    else:
        with sqlite3.connect("helyi.db") as conn:
            conn.execute(
                "INSERT INTO uzenetek (nev, szoveg) VALUES (?, ?)",
                (nev, szoveg)
            )
            conn.commit()

init_db()

@app.get("/")
def fooldal():
    return render_template_string(HTML_SABLON, uzenetek=get_uzenetek())

@app.post("/kuld")
def kuld():
    nev = request.form.get("nev", "").strip()
    szoveg = request.form.get("szoveg", "").strip()
    if nev and szoveg:
        add_uzenet(nev, szoveg)
    return redirect(url_for("fooldal"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
