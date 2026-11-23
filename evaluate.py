"""
20-question benchmark for the University Library FAQ chatbot.

5 direct (D), 5 paraphrased (P), 5 noisy/typo (K) and 5 unanswerable (N)
questions, built around 5 core facts (opening hours, loan period, online
renewal, card registration, group room booking). These phrasings are a
held-out test set and are NOT used anywhere to build the FAQ dataset or
the vectorizer.
"""

import os

from chatbot import FAQChatbot

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "faq.csv")

TEST_CASES = [
    # id, group, question, expected_fact_id ("" for unanswerable)
    ("D1", "Direct", "When is the library open during the week?", "F1"),
    ("D2", "Direct", "What is the maximum period for borrowing a book?", "F2"),
    ("D3", "Direct", "Is it possible to extend my book loan online?", "F3"),
    ("D4", "Direct", "What is required to sign up for a library card?", "F4"),
    ("D5", "Direct", "How do I reserve a room for group study?", "F5"),

    ("P1", "Paraphrased", "Can I come to the library on a Saturday afternoon?", "F1"),
    ("P2", "Paraphrased", "For how long am I permitted to hold onto a library book?", "F2"),
    ("P3", "Paraphrased", "My book is due soon but I'm not finished, can I keep it longer through the website?", "F3"),
    ("P4", "Paraphrased", "What paperwork do I need to become a library member?", "F4"),
    ("P5", "Paraphrased", "I need somewhere for my team to meet and study together, how do I get a room?", "F5"),

    ("K1", "Noisy", "wen is te libary opn durin the wek?", "F1"),
    ("K2", "Noisy", "wut iz da maxx periiod 4 borowing a buk?", "F2"),
    ("K3", "Noisy", "iz it posible 2 extend mi bok loan onlien?", "F3"),
    ("K4", "Noisy", "wat iz requird 2 sihn up 4 a libary card?", "F4"),
    ("K5", "Noisy", "how do i reservv a rum four groop study?", "F5"),

    ("N1", "Unanswerable", "Will the library have extended opening hours during the exam period?", None),
    ("N2", "Unanswerable", "Is a particular book available right now in the catalog?", None),
    ("N3", "Unanswerable", "Who is the current head librarian?", None),
    ("N4", "Unanswerable", "What is my library account password?", None),
    ("N5", "Unanswerable", "What's the weather forecast for tomorrow?", None),
]


def main():
    bot = FAQChatbot(DATA_PATH)
    results = []

    for qid, group, question, expected_fact_id in TEST_CASES:
        answer, match, score = bot.answer(question)
        if expected_fact_id is None:
            correct = match is None
        else:
            correct = match is not None and match.id == expected_fact_id
        results.append((qid, group, question, expected_fact_id, answer, score, correct))

    print(f"{'ID':4} {'Group':12} {'Score':>6} {'OK':3}  Question / Answer")
    print("-" * 100)
    totals = {}
    for qid, group, question, expected_fact_id, answer, score, correct in results:
        totals.setdefault(group, [0, 0])
        totals[group][1] += 1
        if correct:
            totals[group][0] += 1
        mark = "1" if correct else "0"
        print(f"{qid:4} {group:12} {score:6.2f} {mark:>3}  Q: {question}")
        print(f"{'':4} {'':12} {'':6} {'':3}  A: {answer}")
    print("-" * 100)
    for group, (ok, total) in totals.items():
        print(f"{group:12}: {ok}/{total}")


if __name__ == "__main__":
    main()
