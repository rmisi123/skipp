import os
import re
import sqlite3
from flask import Flask, request, redirect, url_for, make_cookie, render_template_string

DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    import psycopg

app = Flask(__name__)

# (Targy neve, heti eloadas, heti gyakorlat)
TARGYAK = [
    ("Projektmenedzsment alapjai", 1, 1),
    ("Tűz és munkavédelem", 2, 0),
    ("Szilárdságtan", 2, 2),
    ("Gépszerkezetek és 3D modellezés", 1, 2),
    ("Matematika 2.", 4, 2),
    ("Hőtan", 2, 2),
    ("Elektrotechnikai alapismeretek", 2, 2),
    ("Digitális hálózatok", 2, 2),
]

HTML_SABLON = """
<!doctype html>
<html lang="hu">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SKIPP — Neptun órakövető</title>
  <style>
    body {
      font-family: Arial, sans-serif;
      max-width: 820px;
      margin: 32px auto;
      padding: 0 16px;
      background: #f7f8fa;
      color: #18181b;
    }
    .card {
      background: #fff;
      border: 1px solid #e4e4e7;
      border-radius: 10px;
      padding: 18px;
      margin-bottom: 16px;
    }
    .top-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    input[type="text"] {
      padding: 10px 12px;
      font-size: 16px;
      text-transform: uppercase;
      letter-spacing: 1px;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      width: 180px;
    }
    button {
      padding: 8px 14px;
      border: 1px solid #cbd5e1;
      border-radius: 6px;
      background: #fff;
      cursor: pointer;
      font-weight: bold;
    }
    button.primary {
      background: #18181b;
      color: #fff;
      border-color: #18181b;
    }
    button.plus {
      background: #fee2e2;
      border-color: #fca5a5;
      color: #991b1b;
      padding: 5px 10px;
    }
    button.minus {
      padding: 5px 10px;
    }
    .stats {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin-top: 12px;
    }
    .stat-box {
      background: #f4f4f5;
      border-radius: 8px;
      padding: 12px;
      text-align: center;
    }
    .stat-num {
      font-size: 24px;
      font-weight: bold;
    }
    .targy-sor {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      padding: 14px 0;
      border-bottom: 1px solid #ececef;
    }
    .targy-sor:last-child {
      border-bottom: none;
    }
    .targy-meta {
      color: #52525b;
      font-size: 13px;
      margin-top: 3px;
    }
    .szamlalok {
      display: flex;
      gap: 18px;
      flex-wrap: wrap;
      align-items: center;
    }
    .blokk {
      background: #fafafa;
      border: 1px solid #e4e4e7;
      border-radius: 8px;
      padding: 8px 12px;
      min-width: 155px;
    }
    .hiba {
      color: #b91c1c;
      margin-top: 8px;
      font-size: 14px;
    }
    .muted {
      color: #71717a;
      font-size: 13px;
    }
  </style>
</head>
<body>
  <div class="card">
    <div class="top-bar">
      <div>
        <h1 style="margin: 0;">SKIPP</h1>
        <div class="muted">Féléves előadás és gyakorlat skipp-napló Neptun-kóddal</div>
      </div>
      {% if neptun %}
        <form method="post" action="/kilepes">
          <button type="submit">Másik Neptun-kód</button>
        </form>
      {% endif %}
    </div>

    {% if not neptun %}
      <form method="post" action="/belepes" style="margin-top: 16px;">
        <label for="neptun"><strong>Add meg a Neptun-kódodat:</strong></label><br>
        <div style="display: flex; gap: 10px; margin-top: 8px; flex-wrap: wrap;">
          <input id="neptun" name="neptun" type="text" maxlength="6" placeholder="PL. ABC123" required>
          <button type="submit" class="primary">Belépés</button>
        </div>
        {% if hiba %}
          <div class="hiba">{{ hiba }}</div>
        {% endif %}
      </form>
    {% else %}
      <div style="margin-top: 14px;">
        Aktív Neptun-kód: <strong>{{ neptun }}</strong>
      </div>
      <div class="stats">
        <div class="stat-box">
          <div class="muted">Összes skippelt előadás</div>
          <div class="stat-num">{{ ossz_eloadas }}</div>
        </div>
        <div class="stat-box">
          <div class="muted">Összes skippelt gyakorlat</div>
          <div class="stat-num">{{ ossz_gyakorlat }}</div>
        </div>
        <div class="stat-box">
          <div class="muted">Összesen skippelve</div>
          <div class="stat-num">{{ ossz_mind }}</div>
        </div>
      </div>
    {% endif %}
  </div>

  {% if neptun %}
    <div class="card">
      <h2 style="margin-top: 0;">Tárgyak</h2>
      {% for t in sorok %}
        <div class="targy-sor">
          <div>
            <div><strong>{{ t.targy }}</strong></div>
            <div class="targy-meta">
              Heti óraszám: {{ t.heti_el }} előadás, {{ t.heti_gy }} gyakorlat ·
              Tárgyon belül eddig: <strong>{{ t.el_db + t.gy_db }}</strong>
            </div>
          </div>

          <div class="szamlalok">
            <div class="blokk">
              <div><strong>Előadás: {{ t.el_db }}</strong></div>
              <div style="margin-top: 6px; display: flex; gap: 6px;">
                <form method="post" action="/modosit">
                  <input type="hidden" name="targy" value="{{ t.targy }}">
                  <input type="hidden" name="tipus" value="eloadas">
                  <input type="hidden" name="valtozas" value="1">
                  <button type="submit" class="plus">+1 skip</button>
                </form>
                <form method="post" action="/modosit">
                  <input type="hidden" name="targy" value="{{ t.targy }}">
                  <input type="hidden" name="tipus" value="eloadas">
                  <input type="hidden" name="valtozas" value="-1">
                  <button type="submit" class="minus">-1</button>
                </form>
              </div>
            </div>

            {% if t.heti_gy > 0 %}
              <div class="blokk">
                <div><strong>Gyakorlat: {{ t.gy_db }}</strong></div>
                <div style="margin-top: 6px; display: flex; gap: 6px;">
                  <form method="post" action="/modosit">
                    <input type="hidden" name="targy" value="{{ t.targy }}">
                    <input type="hidden" name="tipus" value="gyakorlat">
                    <input type="hidden" name="valtozas" value="1">
                    <button type="submit" class="plus">+1 skip</button>
                  </form>
                  <form method="post" action="/modosit">
                    <input type="hidden" name="targy" value="{{ t.targy }}">
                    <input type="hidden" name="tipus" value="gyakorlat">
                    <input type="hidden" name="valtozas" value="-1">
                    <button type="submit" class="minus">-1</button>
                  </form>
                </div>
              </div>
            {% else %}
              <div class="blokk" style="opacity: 0.6;">
                <div><strong>Gyakorlat: -</strong></div>
                <div class="muted" style="margin-top: 8px;">Nincs a tárgyhoz</div>
              </div>
            {% endif %}
          </div>
        </div>
      {% endfor %}
    </div>
  {% endif %}
</body>
</html>
"""

def init_db():
    try:
        if DATABASE_URL:
            with psycopg.connect(DATABASE_URL) as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS skipp_naplo (
                            neptun TEXT NOT NULL,
                            targy TEXT NOT NULL,
                            eloadas_db INTEGER NOT NULL DEFAULT 0,
                            gyakorlat_db INTEGER NOT NULL DEFAULT 0,
                            PRIMARY KEY (neptun, targy)
                        )
                    """)
                conn.commit()
        else:
            with sqlite3.connect("helyi.db") as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS skipp_naplo (
                        neptun TEXT NOT NULL,
                        targy TEXT NOT NULL,
                        eloadas_db INTEGER NOT NULL DEFAULT 0,
                        gyakorlat_db INTEGER NOT NULL DEFAULT 0,
                        PRIMARY KEY (neptun, targy)
                    )
                """)
                conn.commit()
    except Exception as e:
        print("Adatbazis init hiba:", e)

def adatokat_leker(neptun):
    mentett = {}
    try:
        if DATABASE_URL:
            with psycopg.connect(DATABASE_URL) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT targy, eloadas_db, gyakorlat_db FROM skipp_naplo WHERE neptun = %s",
                        (neptun,)
                    )
                    for targy, el_db, gy_db in cur.fetchall():
                        mentett[targy] = (el_db, gy_db)
        else:
            with sqlite3.connect("helyi.db") as conn:
                for targy, el_db, gy_db in conn.execute(
                    "SELECT targy, eloadas_db, gyakorlat_db FROM skipp_naplo WHERE neptun = ?",
                    (neptun,)
                ).fetchall():
                    mentett[targy] = (el_db, gy_db)
    except Exception as e:
        print("Lekeresi hiba:", e)

    sorok = []
    ossz_el = 0
    ossz_gy = 0
    for targy, heti_el, heti_gy in TARGYAK:
        el_db, gy_db = mentett.get(targy, (0, 0))
        ossz_el += el_db
        ossz_gy += gy_db
        sorok.append({
            "targy": targy,
            "heti_el": heti_el,
            "heti_gy": heti_gy,
            "el_db": el_db,
            "gy_db": gy_db,
        })
    return sorok, ossz_el, ossz_gy, ossz_el + ossz_gy

def skipp_modosit(neptun, targy, tipus, valtozas):
    targy_nevek = {t[0] for t in TARGYAK}
    if targy not in targy_nevek:
        return
    try:
        if DATABASE_URL:
            with psycopg.connect(DATABASE_URL) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT eloadas_db, gyakorlat_db FROM skipp_naplo WHERE neptun = %s AND targy = %s",
                        (neptun, targy)
                    )
                    row = cur.fetchone()
                    el_db, gy_db = row if row else (0, 0)
                    if tipus == "eloadas":
                        el_db = max(0, el_db + valtozas)
                    elif tipus == "gyakorlat":
                        gy_db = max(0, gy_db + valtozas)
                    else:
                        return
                    cur.execute("""
                        INSERT INTO skipp_naplo (neptun, targy, eloadas_db, gyakorlat_db)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT (neptun, targy)
                        DO UPDATE SET eloadas_db = EXCLUDED.eloadas_db, gyakorlat_db = EXCLUDED.gyakorlat_db
                    """, (neptun, targy, el_db, gy_db))
                conn.commit()
        else:
            with sqlite3.connect("helyi.db") as conn:
                row = conn.execute(
                    "SELECT eloadas_db, gyakorlat_db FROM skipp_naplo WHERE neptun = ? AND targy = ?",
                    (neptun, targy)
                ).fetchone()
                el_db, gy_db = row if row else (0, 0)
                if tipus == "eloadas":
                    el_db = max(0, el_db + valtozas)
                elif tipus == "gyakorlat":
                    gy_db = max(0, gy_db + valtozas)
                else:
                    return
                conn.execute("""
                    INSERT INTO skipp_naplo (neptun, targy, eloadas_db, gyakorlat_db)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(neptun, targy)
                    DO UPDATE SET eloadas_db = excluded.eloadas_db, gyakorlat_db = excluded.gyakorlat_db
                """, (neptun, targy, el_db, gy_db))
                conn.commit()
    except Exception as e:
        print("Modositasi hiba:", e)

init_db()

def aktualis_neptun():
    kod = (request.cookies.get("neptun_kod") or "").strip().upper()
    if re.fullmatch(r"[A-Z0-9]{6}", kod):
        return kod
    return None

@app.get("/")
def fooldal():
    neptun = aktualis_neptun()
    if not neptun:
        return render_template_string(HTML_SABLON, neptun=None, hiba=None)
    sorok, ossz_el, ossz_gy, ossz_mind = adatokat_leker(neptun)
    return render_template_string(
        HTML_SABLON,
        neptun=neptun,
        hiba=None,
        sorok=sorok,
        ossz_eloadas=ossz_el,
        ossz_gyakorlat=ossz_gy,
        ossz_mind=ossz_mind,
    )

@app.post("/belepes")
def belepes():
    kod = (request.form.get("neptun") or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{6}", kod):
        return render_template_string(
            HTML_SABLON,
            neptun=None,
            hiba="Adj meg egy érvényes, 6 karakteres (betű és szám) Neptun-kódot!"
        )
    resp = make_cookie_resp = make_response(redirect(url_for("fooldal")))
    resp.set_cookie("neptun_kod", kod, max_age=60 * 60 * 24 * 180, samesite="Lax")
    return resp

@app.post("/kilepes")
def kilepes():
    resp = make_response(redirect(url_for("fooldal")))
    resp.delete_cookie("neptun_kod")
    return resp

@app.post("/modosit")
def modosit():
    neptun = aktualis_neptun()
    if not neptun:
        return redirect(url_for("fooldal"))
    targy = request.form.get("targy", "")
    tipus = request.form.get("tipus", "")
    try:
        valtozas = int(request.form.get("valtozas", "0"))
    except ValueError:
        valtozas = 0
    if valtozas in (1, -1):
        skipp_modosit(neptun, targy, tipus, valtozas)
    return redirect(url_for("fooldal"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
