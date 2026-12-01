"""Web interface (Flask) for the University Library FAQ chatbot."""

import os

from flask import Flask, jsonify, render_template, request

from chatbot import FAQChatbot

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "faq.csv")

app = Flask(__name__)
bot = FAQChatbot(DATA_PATH)


@app.get("/")
def index():
    return render_template("index.html", faqs=bot.entries, threshold=bot.threshold)


@app.post("/api/ask")
def ask():
    question = (request.get_json(silent=True) or {}).get("question", "").strip()
    if not question:
        return jsonify(error="Empty question"), 400

    answer, match, score = bot.answer(question)
    return jsonify(
        answer=answer,
        known=match is not None,
        matched_id=match.id if match else None,
        matched_question=match.question if match else None,
        source=match.source if match else None,
        score=round(float(score), 3),
        threshold=bot.threshold,
    )


if __name__ == "__main__":
    app.run(debug=False, port=5000)
