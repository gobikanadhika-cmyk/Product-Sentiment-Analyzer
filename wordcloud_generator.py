import csv
from wordcloud import WordCloud
import matplotlib.pyplot as plt

reviews = []

with open("data/reviews.csv", "r", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        review = row.get("Review", "")
        if review:
            reviews.append(review)

text = " ".join(reviews)

if text.strip():
    wordcloud = WordCloud(
        width=1000,
        height=500,
        background_color="white"
    ).generate(text)

    wordcloud.to_file("static/wordcloud.png")

    print("Word Cloud Generated Successfully!")
else:
    print("No reviews found!")