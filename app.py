import os
from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)

# Egyszerű memóriában tárolt üzenetek (újraindításkor törlődik; később cserélhető adatbázisra)
uzenetek = [
    {"nev": "Rendszer", "szoveg": "Működik az első Python backend az Azure-on!"}
]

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

@app.get("/")
def fooldal():
    return render_template_string(HTML_SABLON, uzenetek=uzenetek)

@app.post("/kuld")
def kuld():
    nev = request.form.get("nev", "").strip()
    szoveg = request.form.get("szoveg", "").strip()
    if nev and szoveg:
        uzenetek.insert(0, {"nev": nev, "szoveg": szoveg})
    return redirect(url_for("fooldal"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)