import os
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, g

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-prod-please")

ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "oearh2026")
DB_PATH = os.environ.get("DB_PATH", os.path.join(os.path.dirname(__file__), "clan.db"))


def get_db():
    db = getattr(g, "_db", None)
    if db is None:
        db = g._db = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_db(exc):
    db = getattr(g, "_db", None)
    if db is not None:
        db.close()


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nickname TEXT NOT NULL,
        rank TEXT NOT NULL,
        description TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT
    )""")
    defaults = {
        "clan_name": "ОСН «ЧЕРЕП»",
        "clan_tagline": "Сила. Честь. Братство.",
        "clan_about": "ОСН «ЧЕРЕП» — элитный клан, объединяющий лучших бойцов. Мы ценим дисциплину, верность и взаимовыручку. Присоединяйся к нам — стань частью легенды.",
        "discord_url": "https://discord.gg/your-invite",
        "rules": "1. Уважай каждого участника клана.\n2. Никаких оскорблений и токсичности.\n3. Соблюдай иерархию и слушай командиров.\n4. Активность в Discord обязательна.\n5. Запрещены читы и нечестная игра.\n6. Представляй клан с честью."
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings(key, value) VALUES(?,?)", (k, v))
    conn.commit()
    conn.close()


def get_setting(key, default=""):
    row = get_db().execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(key, value):
    db = get_db()
    db.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))
    db.commit()


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return f(*a, **kw)
    return wrapper


@app.route("/")
def index():
    db = get_db()
    members = db.execute("SELECT * FROM members ORDER BY id ASC").fetchall()
    rules_raw = get_setting("rules", "")
    rules = [r.strip() for r in rules_raw.split("\n") if r.strip()]
    return render_template("index.html",
        clan_name=get_setting("clan_name"),
        clan_tagline=get_setting("clan_tagline"),
        clan_about=get_setting("clan_about"),
        discord_url=get_setting("discord_url"),
        rules=rules,
        members=members,
    )


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        password = request.form.get("password", "")
        if password == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Неверный пароль", "error")
    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
    db = get_db()
    if request.method == "POST":
        action = request.form.get("action")
        if action == "settings":
            for k in ("clan_name", "clan_tagline", "clan_about", "discord_url", "rules"):
                set_setting(k, request.form.get(k, ""))
            flash("Настройки сохранены", "success")
        elif action == "add_member":
            db.execute("INSERT INTO members(nickname, rank, description) VALUES(?,?,?)",
                       (request.form.get("nickname", "").strip(),
                        request.form.get("rank", "").strip(),
                        request.form.get("description", "").strip()))
            db.commit()
            flash("Участник добавлен", "success")
        elif action == "delete_member":
            db.execute("DELETE FROM members WHERE id=?", (request.form.get("id"),))
            db.commit()
            flash("Участник удалён", "success")
        elif action == "edit_member":
            db.execute("UPDATE members SET nickname=?, rank=?, description=? WHERE id=?",
                       (request.form.get("nickname", "").strip(),
                        request.form.get("rank", "").strip(),
                        request.form.get("description", "").strip(),
                        request.form.get("id")))
            db.commit()
            flash("Участник обновлён", "success")
        return redirect(url_for("admin"))

    members = db.execute("SELECT * FROM members ORDER BY id ASC").fetchall()
    settings = {k: get_setting(k) for k in ("clan_name", "clan_tagline", "clan_about", "discord_url", "rules")}
    return render_template("admin.html", members=members, settings=settings)


with app.app_context():
    init_db()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
