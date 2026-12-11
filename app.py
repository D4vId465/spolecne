from flask import Flask, render_template, session, redirect, url_for, abort
from main import main_bp
from data_uzivatele import uzivatele
from auth import auth_bp
from db.db import init_db, close_db, get_db
import click
from werkzeug.security import generate_password_hash


def create_app():
    app = Flask(__name__)
    app.secret_key = "zmen-me-na-nejaky-dlouhy-nahodny-retezec"
    app.register_blueprint(main_bp, url_prefix="/main")
    app.register_blueprint(auth_bp, url_prefix="/auth")

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/admin")
    def admin():
        if session.get('uzivatel_id') is None:
            return redirect(url_for('auth.login'))

        if session.get('uzivatel_role') != 'admin':
            abort(403)
        return render_template("admin.html", uzivatele=uzivatele)

    return app

app = create_app()

@app.cli.command()
def initdb():
    init_db()
    print("Databáze pokeapp je připravena")

@app.cli.command("create-admin")
def create_admin():
    db = get_db()

    email = click.prompt("E-mail administrátora").strip()
    if not email:
        raise click.ClickException("E-mail musí být vyplněný.")

    existujici = db.execute(
        "SELECT id FROM uzivatele WHERE email = ?",
        (email,)
    ).fetchone()

    if existujici is not None:
        raise click.ClickException("Účet s tímto e-mailem už existuje.")

    jmeno = click.prompt("Jméno").strip()
    prijmeni = click.prompt("Příjmení").strip()
    nickname = click.prompt("Přezdívka").strip()
    if not all((jmeno, prijmeni, nickname)):
        raise click.ClickException("Jméno, příjmení a přezdívka musí být vyplněné.")

    heslo = click.prompt(
        "Heslo",
        hide_input=True,
        confirmation_prompt="Zopakuj heslo"
    )

    sql = """
        INSERT INTO uzivatele
            (jmeno, prijmeni, email, nickname, role, password_hash)
        VALUES (?, ?, ?, ?, 'admin', ?)
        ON CONFLICT(email) DO NOTHING
    """

    with db:
        kurzor = db.execute(sql, (
            jmeno, prijmeni, email, nickname, generate_password_hash(heslo)
        ))

    if kurzor.rowcount == 0:
        raise click.ClickException("Účet s tímto e-mailem už existuje.")

    click.echo(f"Administrátor {email} byl vytvořen. ID: {kurzor.lastrowid}")
if __name__ == "__main__":
    app.run(debug=True)