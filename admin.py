
from pathlib import Path
import sqlite3
import secrets
import hashlib
import os
import smtplib

from datetime import datetime, timedelta, timezone
from contextlib import closing

from functools import wraps

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, session, abort
)

from werkzeug.security import (
    check_password_hash,
    generate_password_hash
)

from email.message import EmailMessage

from dotenv import load_dotenv

load_dotenv(override=True)


# ==========================================
# ADMIN CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "mmu_navigator.db"

admin_bp = Blueprint("admin", __name__)

ADMIN_REGISTRATION_CODE = "mmunaviadmin"


# ==========================================
# DATABASE
# ==========================================

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with sqlite3.connect(DATABASE) as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS password_reset_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at TEXT NOT NULL,
                used INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (admin_id) REFERENCES admins(id)
            )
        """)

        columns = [
            row[1]
            for row in db.execute(
                "PRAGMA table_info(admins)"
            ).fetchall()
        ]

        if "name" not in columns:
            db.execute(
                "ALTER TABLE admins ADD COLUMN name TEXT"
            )


# ==========================================
# CSRF PROTECTION
# ==========================================

def generate_csrf_token():
    token = session.get("_csrf_token")

    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token

    return token


@admin_bp.app_context_processor
def inject_csrf_token():
    return {"csrf_token": generate_csrf_token}


def validate_csrf_token():
    submitted_token = request.form.get("csrf_token", "")
    session_token = session.get("_csrf_token", "")

    if (
        not session_token
        or not secrets.compare_digest(
            submitted_token, session_token
        )
    ):
        abort(400, description="Invalid or missing CSRF token.")

def admin_required(view):
    @wraps(view)
    def wrapped(*args,**kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("admin.admin_login"))
        return view(*args,**kwargs)
    return wrapped
# Email Function
def send_reset_email(recipient, reset_url):

    mail_username = os.getenv("MAIL_USERNAME")
    mail_password = os.getenv("MAIL_PASSWORD")

    if not mail_username or not mail_password:
      print("Email credentials are missing.")
      return False

    msg = EmailMessage()

    msg["Subject"] = "MMU Navigator - Password Reset"
    msg["From"] = mail_username
    msg["To"] = recipient

    msg.set_content(f"""
Hello,

We received a request to reset your MMU Navigator admin password.

Click the link below to reset your password:

{reset_url}

This link will expire in 15 minutes.

If you did not request a password reset, you can ignore this email.

Regards,
MMU Navigator Team
""")

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()

            server.login(
                mail_username,
                mail_password
            )

            server.send_message(msg)

        return True

    except Exception as e:
        print("Failed to send password reset email:", e)
        return False


# ==========================================
# ADMIN LOGIN
# ==========================================

@admin_bp.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if session.get("admin_id"):
        return redirect(url_for("dashboard.admin_dashboard"))

    error = None

    if request.method == "POST":

        validate_csrf_token()

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with closing(get_db()) as db:
            admin = db.execute(
                "SELECT * FROM admins WHERE email = ?",
                (email,)
            ).fetchone()

        if admin and check_password_hash(
            admin["password_hash"], password
        ):

            session.clear()

            session["admin_id"] = admin["id"]
            session["admin_email"] = admin["email"]
            session["admin_name"] = admin["name"]

            return redirect(url_for("dashboard.admin_dashboard"))

        else:
            error = "Incorrect email or password. Please try again."

    return render_template("admin_login.html", error=error)


# ==========================================
# ADMIN REGISTRATION
# ==========================================

@admin_bp.route("/admin/register", methods=["GET", "POST"])
def admin_register():

    error = None

    if request.method == "POST":

        validate_csrf_token()

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        registration_code = request.form.get("registration_code", "")

        if not name or not email or not password or not confirm_password:
            error = "Please fill in all fields."

        elif len(password) < 8:
            error = "Password must be at least 8 characters long."

        elif password != confirm_password:
            error = "Passwords do not match."

        elif registration_code != ADMIN_REGISTRATION_CODE:
            error = "Invalid admin registration code."

        else:
            with closing(get_db()) as db:

                existing_admin = db.execute(
                    "SELECT id FROM admins WHERE email = ?",
                    (email,)
                ).fetchone()

                if existing_admin:
                    error = "An account with this email already exists."

                else:
                    password_hash = generate_password_hash(password)

                    db.execute(
                        """
                        INSERT INTO admins (name, email, password_hash)
                        VALUES (?, ?, ?)
                        """,
                        (name, email, password_hash)
                    )

                    db.commit()

                    return redirect(url_for("admin.admin_login"))

    return render_template("admin_register.html", error=error)


# ==========================================
# ADMIN LOGOUT
# ==========================================

@admin_bp.route("/logout", methods=["POST"])
def logout():

    validate_csrf_token()

    session.clear()

    return redirect(url_for("home"))


# ==========================================
# FORGOT PASSWORD
# ==========================================

@admin_bp.route("/admin/forgot-password", methods=["GET", "POST"])
def forgot_password():

    message = None

    if request.method == "POST":
        validate_csrf_token()

        email = request.form.get("email", "").strip().lower()

        if email:
            with closing(get_db()) as db:

                admin = db.execute(
                    "SELECT id FROM admins WHERE email = ?",
                    (email,)
                ).fetchone()

                if admin:

                    token = secrets.token_urlsafe(32)

                    token_hash = hashlib.sha256(
                        token.encode()
                    ).hexdigest()

                    expires_at = (
                        datetime.now(timezone.utc)
                        + timedelta(minutes=15)
                    ).isoformat()

                    db.execute(
                        """
                        UPDATE password_reset_tokens
                        SET used = 1
                        WHERE admin_id = ? AND used = 0
                        """,
                        (admin["id"],)
                    )

                    db.execute(
                        """
                        INSERT INTO password_reset_tokens
                        (admin_id, token_hash, expires_at)
                        VALUES (?, ?, ?)
                        """,
                        (admin["id"], token_hash, expires_at)
                    )

                    db.commit()

                    reset_url = url_for(
                        "admin.reset_password",
                        token=token,
                        _external=True
                    )

                    email_sent = send_reset_email(email, reset_url)

                    if not email_sent:
                      print("Password reset email could not be delivered.")

                    message = "If the account exists, a password reset link will be sent."

    return render_template("forgot_password.html", message=message)


# ==========================================
# RESET PASSWORD
# ==========================================

@admin_bp.route("/admin/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):

    error = None

    token_hash = hashlib.sha256(token.encode()).hexdigest()

    with closing(get_db()) as db:

        reset_record = db.execute(
            """
            SELECT *
            FROM password_reset_tokens
            WHERE token_hash = ? AND used = 0
            """,
            (token_hash,)
        ).fetchone()

        if not reset_record:
            return "Invalid or already used reset link.", 400

        expires_at = datetime.fromisoformat(
            reset_record["expires_at"]
        )

        if datetime.now(timezone.utc) >= expires_at:

            db.execute(
                "UPDATE password_reset_tokens SET used = 1 WHERE id = ?",
                (reset_record["id"],)
            )

            db.commit()

            return "This reset link has expired. Please request a new one.", 400

        if request.method == "POST":

            validate_csrf_token()

            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            if not password or not confirm_password:
                error = "Please fill in both password fields."

            elif len(password) < 8:
                error = "Password must be at least 8 characters long."

            elif password != confirm_password:
                error = "Passwords do not match."

            else:

                new_password_hash = generate_password_hash(password)

                db.execute(
                    """
                    UPDATE admins
                    SET password_hash = ?
                    WHERE id = ?
                    """,
                    (new_password_hash, reset_record["admin_id"])
                )

                db.execute(
                    """
                    UPDATE password_reset_tokens
                    SET used = 1
                    WHERE id = ?
                    """,
                    (reset_record["id"],)
                )

                db.commit()

                return redirect(url_for("admin.admin_login"))

    return render_template("reset_password.html", error=error)


# ==========================================
# CSS FILES
# ==========================================

@admin_bp.route("/style.css")
def stylesheet():

    css_text = (BASE_DIR / "style.css").read_text(
        encoding="utf-8"
    )

    return css_text, 200, {"Content-Type": "text/css"}


@admin_bp.route("/admin.css")
def admin_stylesheet():

    css_text = (BASE_DIR / "admin.css").read_text(
        encoding="utf-8"
    )

    return css_text, 200, {"Content-Type": "text/css"}
