import os
import csv
import logging
from datetime import datetime
from flask import Blueprint, render_template, request, jsonify
from src.predict import predict_sentiment

main = Blueprint("main", __name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY_PATH = os.path.join(BASE_DIR, "prediction_history.csv")
LOG_PATH = os.path.join(BASE_DIR, "logs", "project.log")

os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def validate_review(review: str):
    if not review or not review.strip():
        return "Review cannot be empty."
    if len(review.strip()) < 3:
        return "Review is too short."
    if len(review.strip()) > 2000:
        return "Review is too long."
    return None


def save_history(movie, category, review, prediction, confidence):
    file_exists = os.path.exists(HISTORY_PATH)

    with open(HISTORY_PATH, mode="a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["time", "movie", "category", "review", "prediction", "confidence"])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            movie,
            category,
            review,
            prediction,
            confidence if confidence is not None else "N/A"
        ])


def read_history():
    if not os.path.exists(HISTORY_PATH):
        return []

    with open(HISTORY_PATH, mode="r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)

    return list(reversed(rows[-10:]))


@main.route("/", methods=["GET"])
def dashboard():
    return render_template("index.html", active_page="dashboard")


@main.route("/prediction", methods=["GET", "POST"])
def prediction():
    prediction = None
    confidence = None
    review = ""
    movie = ""
    category = ""
    error = None

    if request.method == "POST":
        review = request.form.get("review", "").strip()
        movie = request.form.get("movie", "").strip()
        category = request.form.get("category", "").strip()

        error = validate_review(review)

        if not error:
            try:
                result = predict_sentiment(review)
                prediction = result["prediction"]
                confidence = result["confidence"]

                save_history(movie, category, review, prediction, confidence)

            except Exception:
                error = "Something went wrong during prediction."

    return render_template(
        "index.html",
        active_page="prediction",
        prediction=prediction,
        confidence=confidence,
        review=review,
        movie=movie,
        category=category,
        error=error
    )


@main.route("/model-info", methods=["GET"])
def model_info():
    return render_template("index.html", active_page="model_info")


@main.route("/results", methods=["GET"])
def results():
    history = read_history()
    return render_template("index.html", active_page="results", history=history)