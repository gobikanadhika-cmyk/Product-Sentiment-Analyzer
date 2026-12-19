import csv
import os
from flask import Flask, render_template, request, send_file
from sentiment import analyze_sentiment
from wordcloud import WordCloud

app = Flask(__name__)


@app.route("/")
def home():
    csv_file = "data/reviews.csv"
    history = []

    if os.path.exists(csv_file):
        with open(csv_file, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            history = list(reader)

    product_summary = {}

    for row in history:
        product = row.get("Product Name", "Unknown")
        sentiment = row.get("Sentiment", "")

        if product not in product_summary:
            product_summary[product] = {
                "Positive": 0,
                "Negative": 0,
                "Neutral": 0
            }

        if sentiment in product_summary[product]:
            product_summary[product][sentiment] += 1

    return render_template(
        "index.html",
        history=history,
        product_summary=product_summary
    )


@app.route("/analyze", methods=["POST"])
def analyze():
    reviews_text = request.form.get("reviews", "").strip()
    product_name = request.form.get("product_name", "").strip()

    reviews = [
        review.strip()
        for review in reviews_text.splitlines()
        if review.strip()
    ]

    results = []

    for review in reviews:
        sentiment = analyze_sentiment(review)
        results.append({
            "review": review,
            "sentiment": sentiment
        })

    os.makedirs("data", exist_ok=True)

    csv_file = "data/reviews.csv"
    file_exists = os.path.exists(csv_file) and os.path.getsize(csv_file) > 0

    with open(csv_file, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["Product Name", "Review", "Sentiment"]
        )

        if not file_exists:
            writer.writeheader()

        for result in results:
            writer.writerow({
                "Product Name": product_name,
                "Review": result["review"],
                "Sentiment": result["sentiment"]
            })

    positive = sum(1 for r in results if r["sentiment"] == "Positive")
    negative = sum(1 for r in results if r["sentiment"] == "Negative")
    neutral = sum(1 for r in results if r["sentiment"] == "Neutral")

    total_reviews = len(results)
    all_reviews = []

    with open(csv_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            review = row.get("Review", "")
            if review:
                all_reviews.append(review)

    text = " ".join(all_reviews)

    if text.strip():
        wordcloud = WordCloud(
            width=1000,
            height=500,
            background_color="white"
        ).generate(text)

        wordcloud.to_file("static/wordcloud.png")

    history = []

    with open(csv_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        history = list(reader)

    product_summary = {}

    for row in history:
        product = row.get("Product Name", "Unknown")
        sentiment = row.get("Sentiment", "")

        if product not in product_summary:
            product_summary[product] = {
                "Positive": 0,
                "Negative": 0,
                "Neutral": 0
            }

        if sentiment in product_summary[product]:
            product_summary[product][sentiment] += 1

    return render_template(
        "index.html",
        results=results,
        product_name=product_name,
        positive=positive,
        negative=negative,
        neutral=neutral,
        total_reviews=total_reviews,
        history=history,
        product_summary=product_summary
    )
@app.route("/delete_review", methods=["POST"])
def delete_review():
    row_index = int(request.form.get("row_index"))

    csv_file = "data/reviews.csv"

    with open(csv_file, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        history = list(reader)
        fieldnames = reader.fieldnames

    if 0 <= row_index < len(history):
        history.pop(row_index)

    with open(csv_file, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(history)

    return render_template(
        "index.html",
        history=history,
        results=[],
        product_name="",
        positive=0,
        negative=0,
        neutral=0,
        total_reviews=0
    )


@app.route("/download")
def download():
    return send_file(
        "data/reviews.csv",
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(debug=True)