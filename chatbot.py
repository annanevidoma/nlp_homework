"""
University Library FAQ chatbot.

Method: TF-IDF retrieval + cosine similarity + an unknown-question threshold.

Pipeline:
    user question -> TF-IDF vectorize -> cosine similarity against FAQ questions
    -> best match above threshold -> return its answer
    -> best match below threshold  -> return a fallback "don't know" response
"""

import csv
from dataclasses import dataclass

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

DEFAULT_THRESHOLD = 0.3
FALLBACK_ANSWER = "Sorry, I don't have information about that in the library FAQ."


@dataclass
class FAQEntry:
    id: str
    question: str
    answer: str
    source: str
    alt_phrasings: list[str]


def load_faq(csv_path: str) -> list[FAQEntry]:
    entries = []
    with open(csv_path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            alt = [p.strip() for p in row.get("alt_phrasings", "").split("|") if p.strip()]
            entries.append(FAQEntry(row["id"], row["question"], row["answer"], row["source"], alt))
    return entries


class FAQChatbot:
    """
    Retrieval-based FAQ chatbot.

    Each FAQ entry can contribute several training phrasings (its canonical
    question plus optional alternate phrasings) so the vectorizer sees more
    than one way of asking the same thing. The benchmark's paraphrased/noisy
    test questions are never added here - they stay unseen at test time.
    """

    def __init__(self, csv_path: str, threshold: float = DEFAULT_THRESHOLD):
        self.entries = load_faq(csv_path)
        self.threshold = threshold

        training_texts = []
        self.text_to_entry_idx = []
        for idx, entry in enumerate(self.entries):
            for phrasing in [entry.question, *entry.alt_phrasings]:
                training_texts.append(phrasing)
                self.text_to_entry_idx.append(idx)

        self.vectorizer = TfidfVectorizer(lowercase=True, stop_words="english")
        self.training_matrix = self.vectorizer.fit_transform(training_texts)

    def answer(self, user_question: str) -> tuple[str, FAQEntry | None, float]:
        """Return (answer_text, matched_entry_or_None, similarity_score)."""
        query_vec = self.vectorizer.transform([user_question])
        similarities = cosine_similarity(query_vec, self.training_matrix)[0]
        best_idx = similarities.argmax()
        best_score = similarities[best_idx]

        if best_score < self.threshold:
            return FALLBACK_ANSWER, None, best_score

        match = self.entries[self.text_to_entry_idx[best_idx]]
        return match.answer, match, best_score
