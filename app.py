from __future__ import annotations

from pathlib import Path
from flask import Flask, redirect, render_template, request, url_for, flash

from agents.coordinator import CoordinatorAgent
from db import DB_PATH, connect_db, init_db

app = Flask(__name__)
app.secret_key = "esports-ai-agent-demo"

init_db()
coordinator = CoordinatorAgent(str(DB_PATH))


def query_one(sql: str, params=()):
    with connect_db() as conn:
        return conn.execute(sql, params).fetchone()


def query_all(sql: str, params=()):
    with connect_db() as conn:
        return conn.execute(sql, params).fetchall()


@app.route("/")
def index():
    data_result = coordinator.data_agent.analyze()
    member_result = coordinator.member_agent.analyze()
    device_result = coordinator.device_agent.analyze()
    schedule_result = coordinator.schedule_agent.analyze()
    seats = query_all("SELECT code, area, status FROM seats ORDER BY id")
    devices = query_all("SELECT code, area, status, use_hours, last_maintenance FROM devices ORDER BY id LIMIT 12")
    members = query_all("SELECT name, balance, total_spent, last_visit FROM members ORDER BY total_spent DESC LIMIT 8")
    recent_orders = query_all(
        """
        SELECT o.amount, o.order_date, o.created_at, o.seat_code, m.name
        FROM orders o LEFT JOIN members m ON m.id = o.member_id
        ORDER BY o.created_at DESC LIMIT 8
        """
    )
    return render_template(
        "index.html",
        data=data_result,
        member=member_result,
        device=device_result,
        schedule=schedule_result,
        seats=seats,
        devices=devices,
        members=members,
        recent_orders=recent_orders,
    )


@app.route("/ask", methods=["GET", "POST"])
def ask():
    question = request.form.get("question", "").strip()
    results = []
    if request.method == "POST":
        if not question:
            flash("请输入一个问题，例如：今天哪些机器使用率比较高？")
        else:
            results = coordinator.route(question)
    return render_template("ask.html", question=question, results=results)


@app.route("/report")
def report():
    content = coordinator.daily_report()
    return render_template("report.html", content=content)


@app.route("/report/download")
def report_download():
    content = coordinator.daily_report()
    report_path = Path("运营日报.txt")
    report_path.write_text(content, encoding="utf-8")
    return content, 200, {
        "Content-Type": "text/plain; charset=utf-8",
        "Content-Disposition": "attachment; filename=operation_report.txt",
    }


@app.route("/reset")
def reset_data():
    init_db(force=True)
    flash("演示数据已经重置。")
    return redirect(url_for("index"))


if __name__ == "__main__":
    print("电竞馆 AI 智能运营助手启动中……")
    print("请在浏览器中打开：http://127.0.0.1:5000")
    app.run(debug=True, host="127.0.0.1", port=5000)
