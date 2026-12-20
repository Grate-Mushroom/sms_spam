import logging
import os
from secrets import token_hex

import httpx
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.wrappers import Response

from web.auth_repository import SqlAccountRepository
from web.auth_service import AuthService
from web.ml_client import predict_sms
from web.prediction_repository import SqlPredictionRepository
from web.prediction_service import PredictionService

app = Flask(__name__)
app.logger.setLevel(logging.INFO)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") or token_hex(32)
CSRFProtect(app)

api_url = os.getenv("ML_API_URL", "http://127.0.0.1:8000")

auth = AuthService(
    SqlAccountRepository(),
    generate_password_hash,
    check_password_hash,
)

prediction_service = PredictionService(SqlPredictionRepository())


@app.route("/register", methods=["GET", "POST"])
def register() -> str | Response:
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        error = auth.register(username, password)

        if error is None:
            app.logger.info("Создана учётная запись")
            flash("Учётная запись создана. Выполните вход.")
            return redirect(url_for("login"))

        flash(error)

    return render_template("auth.html", registering=True)


@app.route("/login", methods=["GET", "POST"])
def login() -> str | Response:
    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        account = auth.login(username, password)

        if account is not None:
            session.clear()
            session["user_id"] = account.id
            app.logger.info("Вход выполнен")
            return redirect(url_for("index"))

        flash("Неверный логин или пароль.")

    return render_template("auth.html", registering=False)


@app.post("/logout")
def logout() -> Response:
    session.clear()
    return redirect(url_for("login"))


@app.route("/", methods=["GET", "POST"])
def index() -> str | Response:
    if "user_id" not in session:
        return redirect(url_for("login"))

    text = ""
    result = None

    if request.method == "POST":
        text = request.form.get("text", "").strip()

        if not 1 <= len(text) <= 1000:
            flash("Введите от 1 до 1000 символов.")
        else:
            try:
                label = predict_sms(api_url, text)
                result = "Спам" if label == "spam" else "Обычное SMS"

                try:
                    prediction_service.save(
                        user_id=int(session["user_id"]),
                        input_data=text,
                        prediction=label,
                    )
                    app.logger.info("Результат проверки сохранён")
                except SQLAlchemyError:
                    app.logger.exception("Не удалось сохранить результат проверки")
                    flash("SMS проверено, но не удалось сохранить результат в истории.")

            except httpx.HTTPError:
                app.logger.exception("Ошибка ML API")
                flash("Не удалось проверить SMS.")

    return render_template("index.html", text=text, result=result)


@app.get("/history")
def history() -> str | Response:
    if "user_id" not in session:
        return redirect(url_for("login"))

    try:
        records = prediction_service.history(int(session["user_id"]))
    except SQLAlchemyError:
        app.logger.exception("Не удалось загрузить историю проверок")
        flash("Не удалось загрузить историю.")
        records = []

    return render_template("history.html", records=records)
