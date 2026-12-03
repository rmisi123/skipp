import os
import re
import sqlite3
from flask import Flask, request, redirect, url_for, make_response, render_template_string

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
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #0b0f17;
      --bg-glow-1: rgba(99, 102, 241, 0.16);
      --bg-glow-2: rgba(16, 185, 129, 0.11);
      --surface: rgba(17, 24, 39, 0.78);
      --surface-elevated: rgba(24, 34, 54, 0.9);
      --surface-soft: rgba(255, 255, 255, 0.035);
      --border: rgba(148, 163, 184, 0.14);
      --border-hover: rgba(129, 140, 248, 0.42);
      --text: #f1f5f9;
      --text-muted: #94a3b8;
      --accent: #6366f1;
      --accent-2: #38bdf8;
      --accent-soft: rgba(99, 102, 241, 0.16);
      --danger: #f43f5e;
      --danger-soft: rgba(244, 63, 94, 0.14);
      --danger-border: rgba(244, 63, 94, 0.35);
      --success: #10b981;
      --success-soft: rgba(16, 185, 129, 0.14);
      --radius-xl: 20px;
      --radius-lg: 14px;
      --radius-md: 10px;
      --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
      --shadow-card: 0 18px 40px -18px rgba(0, 0, 0, 0.65);
    }

    * {
      box-sizing: border-box;
    }

    html {
      scroll-behavior: smooth;
    }

    body {
      margin: 0;
      min-height: 100vh;
      font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      color: var(--text);
      background-color: var(--bg);
      background-image:
        radial-gradient(900px 520px at 10% -8%, var(--bg-glow-1), transparent 65%),
        radial-gradient(760px 480px at 92% 4%, var(--bg-glow-2), transparent 65%);
      background-attachment: fixed;
      padding: 36px 18px 64px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    .container {
      max-width: 900px;
      margin: 0 auto;
    }

    @keyframes fadeSlideUp {
      from {
        opacity: 0;
        transform: translateY(14px) scale(0.99);
      }
      to {
        opacity: 1;
        transform: translateY(0) scale(1);
      }
    }

    @keyframes pulseDot {
      0%, 100% {
        transform: scale(1);
        opacity: 1;
      }
      50% {
        transform: scale(1.35);
        opacity: 0.65;
      }
    }

    .anim-enter {
      animation: fadeSlideUp 0.55s var(--ease-out) both;
    }

    .card {
      background: var(--surface);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid var(--border);
      border-radius: var(--radius-xl);
      padding: 24px;
      margin-bottom: 20px;
      box-shadow: var(--shadow-card);
      transition: border-color 0.28s var(--ease-out), transform 0.28s var(--ease-out);
    }

    .card:hover {
      border-color: rgba(148, 163, 184, 0.24);
    }

    .top-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
    }

    .brand-mark {
      width: 46px;
      height: 46px;
      border-radius: 13px;
      background: linear-gradient(135deg, var(--accent), var(--accent-2));
      display: grid;
      place-items: center;
      font-weight: 800;
      font-size: 18px;
      color: #fff;
      box-shadow: 0 10px 24px -6px rgba(99, 102, 241, 0.55);
      transition: transform 0.35s var(--ease-out);
    }

    .brand-mark:hover {
      transform: rotate(-6deg) scale(1.05);
    }

    h1 {
      margin: 0;
      font-size: 24px;
      font-weight: 800;
      letter-spacing: -0.02em;
    }

    .subtitle {
      color: var(--text-muted);
      font-size: 13.5px;
      margin-top: 2px;
    }

    .neptun-pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 7px 13px;
      border-radius: 999px;
      background: var(--success-soft);
      border: 1px solid rgba(16, 185, 129, 0.28);
      color: #6ee7b7;
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.04em;
    }

    .dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--success);
      animation: pulseDot 2.2s ease-in-out infinite;
    }

    .login-box {
      margin-top: 22px;
      padding-top: 20px;
      border-top: 1px solid var(--border);
    }

    .login-label {
      display: block;
      font-size: 14px;
      font-weight: 600;
      color: #cbd5e1;
      margin-bottom: 10px;
    }

    .login-row {
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
    }

    input[type="text"] {
      padding: 12px 15px;
      font-size: 16px;
      font-weight: 700;
      font-family: inherit;
      text-transform: uppercase;
      letter-spacing: 2.5px;
      color: var(--text);
      background: var(--surface-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      width: 195px;
      outline: none;
      transition: border-color 0.22s var(--ease-out), box-shadow 0.22s var(--ease-out), background 0.22s var(--ease-out);
    }

    input[type="text"]::placeholder {
      color: #64748b;
      letter-spacing: 1.5px;
      font-weight: 600;
    }

    input[type="text"]:focus {
      border-color: var(--accent);
      background: rgba(30, 41, 59, 0.95);
      box-shadow: 0 0 0 4px var(--accent-soft);
    }

    button {
      font-family: inherit;
      font-weight: 700;
      font-size: 13.5px;
      border-radius: var(--radius-md);
      cursor: pointer;
      transition:
        transform 0.18s var(--ease-out),
        background-color 0.22s var(--ease-out),
        border-color 0.22s var(--ease-out),
        box-shadow 0.22s var(--ease-out),
        color 0.22s var(--ease-out);
      user-select: none;
    }

    button:active {
      transform: scale(0.95);
    }

    .btn-ghost {
      padding: 9px 14px;
      background: var(--surface-soft);
      color: #cbd5e1;
      border: 1px solid var(--border);
    }

    .btn-ghost:hover {
      background: rgba(255, 255, 255, 0.08);
      border-color: rgba(148, 163, 184, 0.32);
      color: #fff;
      transform: translateY(-1px);
    }

    .btn-primary {
      padding: 12px 20px;
      background: linear-gradient(135deg, var(--accent), #4f46e5);
      color: #fff;
      border: 1px solid rgba(165, 180, 252, 0.25);
      box-shadow: 0 10px 22px -8px rgba(99, 102, 241, 0.65);
    }

    .btn-primary:hover {
      transform: translateY(-1.5px);
      box-shadow: 0 14px 26px -8px rgba(99, 102, 241, 0.8);
    }

    .btn-plus {
      padding: 7px 12px;
      background: var(--danger-soft);
      color: #fda4af;
      border: 1px solid var(--danger-border);
      font-size: 12.5px;
    }

    .btn-plus:hover {
      background: rgba(244, 63, 94, 0.24);
      border-color: rgba(244, 63, 94, 0.6);
      color: #fff;
      transform: translateY(-1.5px);
      box-shadow: 0 8px 18px -8px rgba(244, 63, 94, 0.65);
    }

    .btn-minus {
      padding: 7px 11px;
      background: var(--surface-soft);
      color: #cbd5e1;
      border: 1px solid var(--border);
      font-size: 12.5px;
    }

    .btn-minus:hover {
      background: rgba(255, 255, 255, 0.09);
      color: #fff;
      transform: translateY(-1px);
    }

    .stats {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 14px;
      margin-top: 20px;
    }

    .stat-box {
      background: var(--surface-soft);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      padding: 16px;
      text-align: left;
      position: relative;
      overflow: hidden;
      transition: transform 0.25s var(--ease-out), border-color 0.25s var(--ease-out);
    }

    .stat-box::after {
      content: "";
      position: absolute;
      inset: 0;
      background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.04) 50%, transparent 70%);
      transform: translateX(-100%);
      transition: transform 0.7s var(--ease-out);
      pointer-events: none;
    }

    .stat-box:hover {
      transform: translateY(-2px);
      border-color: var(--border-hover);
    }

    .stat-box:hover::after {
      transform: translateX(100%);
    }

    .stat-label {
      font-size: 12px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-muted);
    }

    .stat-num {
      font-size: 30px;
      font-weight: 800;
      letter-spacing: -0.03em;
      margin-top: 4px;
      background: linear-gradient(135deg, #ffffff 30%, #cbd5e1 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .section-head {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 10px;
    }

    h2 {
      margin: 0;
      font-size: 18px;
      font-weight: 700;
      letter-spacing: -0.01em;
    }

    .targy-sor {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      padding: 16px;
      margin-top: 12px;
      border-radius: var(--radius-lg);
      background: var(--surface-soft);
      border: 1px solid var(--border);
      transition: transform 0.25s var(--ease-out), border-color 0.25s var(--ease-out), background 0.25s var(--ease-out);
    }

    .targy-sor:hover {
      transform: translateY(-2px);
      border-color: var(--border-hover);
      background: rgba(255, 255, 255, 0.05);
    }

    .targy-info {
      flex: 1 1 250px;
      min-width: 220px;
    }

    .targy-nev {
      font-size: 15.5px;
      font-weight: 700;
      color: #f8fafc;
    }

    .targy-meta {
      color: var(--text-muted);
      font-size: 12.5px;
      margin-top: 4px;
    }

    .meter-wrap {
      margin-top: 10px;
      height: 5px;
      width: 100%;
      max-width: 280px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.14);
      overflow: hidden;
    }

    .meter-fill {
      height: 100%;
      border-radius: 999px;
      background: linear-gradient(90deg, var(--accent), var(--danger));
      transition: width 0.45s var(--ease-out);
    }

    .szamlalok {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      align-items: stretch;
    }

    .blokk {
      background: var(--surface-elevated);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 10px 12px;
      min-width: 154px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      transition: border-color 0.22s var(--ease-out);
    }

    .blokk:hover {
      border-color: rgba(148, 163, 184, 0.28);
    }

    .blokk-cim {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      color: #cbd5e1;
      font-weight: 600;
    }

    .blokk-ertek {
      font-size: 16px;
      font-weight: 800;
      color: #fff;
      font-variant-numeric: tabular-nums;
    }

    .gombok {
      margin-top: 8px;
      display: flex;
      gap: 6px;
    }

    .blokk-disabled {
      opacity: 0.45;
      justify-content: center;
    }

    .hiba {
      color: #fda4af;
      background: var(--danger-soft);
      border: 1px solid var(--danger-border);
      padding: 10px 13px;
      border-radius: var(--radius-md);
      margin-top: 12px;
      font-size: 13.5px;
      font-weight: 500;
      animation: fadeSlideUp 0.3s var(--ease-out) both;
    }

    .muted {
      color: var(--text-muted);
      font-size: 12.5px;
    }

    @media (max-width: 680px) {
      body {
        padding: 20px 12px 48px;
      }
      .card {
        padding: 18px;
        border-radius: 16px;
      }
      .stats {
        grid-template-columns: 1fr;
        gap: 10px;
      }
      .stat-box {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 13px 16px;
      }
      .stat-num {
        margin-top: 0;
        font-size: 24px;
      }
      .szamlalok {
        width: 100%;
      }
      .blokk {
        flex: 1 1 140px;
      }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
      }
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="card anim-enter">
      <div class="top-bar">
        <div class="brand">
          <div class="brand-mark">S</div>
          <div>
            <h1>SKIPP</h1>
            <div class="subtitle">Féléves előadás és gyakorlat skipp-napló Neptun-kóddal</div>
          </div>
        </div>

        {% if neptun %}
          <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
            <div class="neptun-pill">
              <span class="dot"></span>
              <span>{{ neptun }}</span>
            </div>
            <form method="post" action="/kilepes" style="margin: 0;">
              <button type="submit" class="btn-ghost">Másik Neptun-kód</button>
            </form>
          </div>
        {% endif %}
      </div>

      {% if not neptun %}
        <div class="login-box">
          <form method="post" action="/belepes">
            <label for="neptun" class="login-label">Add meg a 6 jegyű Neptun-kódodat az induláshoz:</label>
            <div class="login-row">
              <input id="neptun" name="neptun" type="text" maxlength="6" placeholder="ABC123" autocomplete="off" required>
              <button type="submit" class="btn-primary">Belépés</button>
            </div>
            {% if hiba %}
              <div class="hiba">{{ hiba }}</div>
            {% endif %}
          </form>
        </div>
      {% else %}
        <div class="stats">
          <div class="stat-box">
            <div class="stat-label">Skippelt előadás</div>
            <div class="stat-num">{{ ossz_eloadas }}</div>
          </div>
          <div class="stat-box">
            <div class="stat-label">Skippelt gyakorlat</div>
            <div class="stat-num">{{ ossz_gyakorlat }}</div>
          </div>
          <div class="stat-box">
            <div class="stat-label">Összesen skippelve</div>
            <div class="stat-num">{{ ossz_mind }}</div>
          </div>
        </div>
      {% endif %}
    </div>

    {% if neptun %}
      <div class="card anim-enter" style="animation-delay: 0.08s;">
        <div class="section-head">
          <h2>Féléves tárgyak</h2>
          <span class="muted">Külön előadás és gyakorlat rögzítés</span>
        </div>

        {% for t in sorok %}
          {% set ossz_targy = t.el_db + t.gy_db %}
          {% set arany = ((ossz_targy / 28) * 100) | round(0, 'floor') %}
          {% if arany > 100 %}{% set arany = 100 %}{% endif %}
          <div class="targy-sor" style="animation: fadeSlideUp 0.45s var(--ease-out) {{ loop.index0 * 0.04 }}s both;">
            <div class="targy-info">
              <div class="targy-nev">{{ t.targy }}</div>
              <div class="targy-meta">
                Heti: {{ t.heti_el }} előadás, {{ t.heti_gy }} gyakorlat ·
                Tárgyon belül: <strong style="color: #e2e8f0;">{{ ossz_targy }}</strong>
              </div>
              <div class="meter-wrap" title="Arány 14 hetes bontáshoz viszonyítva">
                <div class="meter-fill" style="width: {{ arany }}%;"></div>
              </div>
            </div>

            <div class="szamlalok">
              <div class="blokk">
                <div class="blokk-cim">
                  <span>Előadás</span>
                  <span class="blokk-ertek">{{ t.el_db }}</span>
                </div>
                <div class="gombok">
                  <form method="post" action="/modosit" style="margin: 0; flex: 1;">
                    <input type="hidden" name="targy" value="{{ t.targy }}">
                    <input type="hidden" name="tipus" value="eloadas">
                    <input type="hidden" name="valtozas" value="1">
                    <button type="submit" class="btn-plus" style="width: 100%;">+1 skip</button>
                  </form>
                  <form method="post" action="/modosit" style="margin: 0;">
                    <input type="hidden" name="targy" value="{{ t.targy }}">
                    <input type="hidden" name="tipus" value="eloadas">
                    <input type="hidden" name="valtozas" value="-1">
                    <button type="submit" class="btn-minus" title="Egy visszavonása">-1</button>
                  </form>
                </div>
              </div>

              {% if t.heti_gy > 0 %}
                <div class="blokk">
                  <div class="blokk-cim">
                    <span>Gyakorlat</span>
                    <span class="blokk-ertek">{{ t.gy_db }}</span>
                  </div>
                  <div class="gombok">
                    <form method="post" action="/modosit" style="margin: 0; flex: 1;">
                      <input type="hidden" name="targy" value="{{ t.targy }}">
                      <input type="hidden" name="tipus" value="gyakorlat">
                      <input type="hidden" name="valtozas" value="1">
                      <button type="submit" class="btn-plus" style="width: 100%;">+1 skip</button>
                    </form>
                    <form method="post" action="/modosit" style="margin: 0;">
                      <input type="hidden" name="targy" value="{{ t.targy }}">
                      <input type="hidden" name="tipus" value="gyakorlat">
                      <input type="hidden" name="valtozas" value="-1">
                      <button type="submit" class="btn-minus" title="Egy visszavonása">-1</button>
                    </form>
                  </div>
                </div>
              {% else %}
                <div class="blokk blokk-disabled">
                  <div class="blokk-cim">
                    <span>Gyakorlat</span>
                    <span class="blokk-ertek">—</span>
                  </div>
                  <div class="muted" style="margin-top: 8px;">Nincs a tárgyhoz</div>
                </div>
              {% endif %}
            </div>
          </div>
        {% endfor %}
      </div>
    {% endif %}
  </div>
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
    resp = make_response(redirect(url_for("fooldal")))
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
