import os
from secrets import token_hex

import httpx
from flask import Flask, flash, render_template, request
from flask_wtf.csrf import CSRFProtect

from ml_client import predict_sms

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY") or token_hex(32)
CSRFProtect(app)

api_url = os.getenv("ML_API_URL", "http://127.0.0.1:8000")


@app.route("/", methods=["GET", "POST"])
def index() -> str:
    text = ""
    result = None

    if request.method == "POST":
        text = request.form.get("text", "").strip()

        if not 1 <= len(text) <= 1000:
            flash("Введи от 1 до 1000 символов.")
        else:
            try:
                label = predict_sms(api_url, text)
                result = "Спам" if label == "spam" else "Обычное SMS"
                app.logger.info("SMS проверено")
            except httpx.HTTPError:
                app.logger.exception("Ошибка ML API")
                flash("Не удалось проверить SMS.")

    return render_template("index.html", text=text, result=result)
