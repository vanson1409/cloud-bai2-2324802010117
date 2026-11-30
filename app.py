import os
from functools import wraps
from flask import Flask, request, jsonify, session, render_template
from werkzeug.security import generate_password_hash, check_password_hash
import pymysql
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

def get_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "appuser_117"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "qlchitieu_db"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )

def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"error": "Vui lòng đăng nhập"}), 401
        return f(*args, **kwargs)
    return wrap

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/auth/me")
def me():
    if "user_id" not in session:
        return jsonify({"authenticated": False})
    return jsonify({"authenticated": True, "user": {"id": session["user_id"], "username": session["username"], "full_name": session["full_name"]}})

@app.route("/api/auth/register", methods=["POST"])
def register():
    d = request.get_json(silent=True) or {}
    u, p, fn = (d.get("username") or "").strip(), d.get("password") or "", (d.get("full_name") or "").strip()
    if len(u) < 3 or len(p) < 6 or not fn:
        return jsonify({"error": "Username >= 3 ký tự, mật khẩu >= 6 ký tự và nhập đủ họ tên."}), 400
    conn = get_db()
    try:
        with conn.cursor() as c:
            c.execute("SELECT id FROM users WHERE username=%s", (u,))
            if c.fetchone():
                return jsonify({"error": "Tên đăng nhập đã tồn tại."}), 409
            c.execute("INSERT INTO users (username, password_hash, full_name) VALUES (%s,%s,%s)", (u, generate_password_hash(p), fn))
            return jsonify({"message": "Đăng ký thành công! Bạn có thể đăng nhập ngay."}), 201
    finally:
        conn.close()

@app.route("/api/auth/login", methods=["POST"])
def login():
    d = request.get_json(silent=True) or {}
    u, p = (d.get("username") or "").strip(), d.get("password") or ""
    conn = get_db()
    try:
        with conn.cursor() as c:
            c.execute("SELECT id, username, password_hash, full_name FROM users WHERE username=%s", (u,))
            user = c.fetchone()
            if not user or not check_password_hash(user["password_hash"], p):
                return jsonify({"error": "Sai tên đăng nhập hoặc mật khẩu."}), 401
            session.update(user_id=user["id"], username=user["username"], full_name=user["full_name"])
            return jsonify({"message": "Đăng nhập thành công!", "user": {"id": user["id"], "username": user["username"], "full_name": user["full_name"]}})
    finally:
        conn.close()

@app.route("/api/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Đã đăng xuất"})

@app.route("/api/expenses", methods=["GET"])
@login_required
def list_expenses():
    conn = get_db()
    try:
        with conn.cursor() as c:
            c.execute("SELECT id, title, category, CAST(amount AS SIGNED) AS amount, DATE_FORMAT(expense_date,'%%Y-%%m-%%d') AS expense_date, note FROM expenses WHERE user_id=%s ORDER BY expense_date DESC, id DESC", (session["user_id"],))
            items = c.fetchall()
            return jsonify({"items": items, "total": sum(x["amount"] for x in items)})
    finally:
        conn.close()

@app.route("/api/expenses", methods=["POST"])
@login_required
def create_expense():
    d = request.get_json(silent=True) or {}
    t, cat, dt, note = (d.get("title") or "").strip(), (d.get("category") or "Khác").strip(), (d.get("expense_date") or "").strip(), (d.get("note") or "").strip()
    try: amt = int(float(d.get("amount") or 0))
    except ValueError: amt = 0
    if not t or amt <= 0 or not dt:
        return jsonify({"error": "Vui lòng nhập tiêu đề, số tiền > 0 và ngày chi."}), 400
    conn = get_db()
    try:
        with conn.cursor() as c:
            c.execute("INSERT INTO expenses (user_id,title,category,amount,expense_date,note) VALUES (%s,%s,%s,%s,%s,%s)", (session["user_id"], t, cat, amt, dt, note))
            return jsonify({"message": "Đã thêm khoản chi", "id": c.lastrowid}), 201
    finally:
        conn.close()

@app.route("/api/expenses/<int:exp_id>", methods=["PUT"])
@login_required
def update_expense(exp_id):
    d = request.get_json(silent=True) or {}
    t, cat, dt, note = (d.get("title") or "").strip(), (d.get("category") or "Khác").strip(), (d.get("expense_date") or "").strip(), (d.get("note") or "").strip()
    try: amt = int(float(d.get("amount") or 0))
    except ValueError: amt = 0
    if not t or amt <= 0 or not dt:
        return jsonify({"error": "Thông tin cập nhật không hợp lệ."}), 400
    conn = get_db()
    try:
        with conn.cursor() as c:
            c.execute("UPDATE expenses SET title=%s,category=%s,amount=%s,expense_date=%s,note=%s WHERE id=%s AND user_id=%s", (t, cat, amt, dt, note, exp_id, session["user_id"]))
            return jsonify({"message": "Đã cập nhật khoản chi"})
    finally:
        conn.close()

@app.route("/api/expenses/<int:exp_id>", methods=["DELETE"])
@login_required
def delete_expense(exp_id):
    conn = get_db()
    try:
        with conn.cursor() as c:
            c.execute("DELETE FROM expenses WHERE id=%s AND user_id=%s", (exp_id, session["user_id"]))
            return jsonify({"message": "Đã xóa khoản chi"})
    finally:
        conn.close()
