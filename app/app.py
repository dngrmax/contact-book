import os
import psycopg
from flask import Flask, request, render_template_string, redirect

app = Flask(__name__)

DB = dict(
    host=os.environ.get("DB_HOST", "db"),
    user=os.environ.get("DB_USER", "app"),
    password=os.environ.get("DB_PASSWORD", ""),
    dbname=os.environ.get("DB_NAME", "contacts"),
    port=5432
)


def get_conn():
    return psycopg.connect(**DB)


def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS contacts (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    phone VARCHAR(30) NOT NULL
                )
            """)


PAGE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Телефонная книга</title>
</head>
<body>
    <h1>Телефонная книга</h1>

    <form method="post" action="/add">
        <input name="name" placeholder="Имя" maxlength="100" required>
        <input name="phone" placeholder="Телефон" maxlength="30" required>
        <button>Добавить</button>
    </form>

    <ul>
    {% for contact in contacts %}
        <li>
            {{ contact[1] }} — {{ contact[2] }}
            <form method="post"
                  action="/delete/{{ contact[0] }}"
                  style="display: inline;">
                <button>Удалить</button>
            </form>
        </li>
    {% endfor %}
    </ul>
</body>
</html>
"""


@app.route("/")
def index():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, phone FROM contacts ORDER BY id")
            contacts = cur.fetchall()

    return render_template_string(PAGE, contacts=contacts)


@app.route("/add", methods=["POST"])
def add():
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()

    if name and phone and len(name) <= 100 and len(phone) <= 30:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO contacts (name, phone) VALUES (%s, %s)",
                    (name, phone)
                )

    return redirect("/")


@app.route("/delete/<int:contact_id>", methods=["POST"])
def delete(contact_id):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM contacts WHERE id = %s",
                (contact_id,)
            )

    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000)