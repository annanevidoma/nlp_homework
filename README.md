# University Library FAQ Chatbot

A simple FAQ chatbot prototype for a university library, built from scratch
(no DialogFlow/Rasa/Bot Framework).

**Method (assigned variant):** TF-IDF retrieval + cosine similarity + an
unknown-question threshold.

## How it works

1. The FAQ dataset ([`data/faq.csv`](data/faq.csv)) holds 18 question/answer
   pairs about library hours, loans, renewals, registration, room booking,
   fines, wifi, printing, etc. Five of them also have a couple of extra
   "training phrasings" (`alt_phrasings` column) so the vectorizer sees more
   than one way of asking the same thing.
2. At startup, [`chatbot.py`](chatbot.py) fits a `TfidfVectorizer`
   (scikit-learn) over every canonical question + alt phrasing in the
   dataset.
3. A user question is vectorized the same way and compared to every training
   phrasing with cosine similarity. The highest-scoring phrasing's FAQ
   answer is returned.
4. If the best similarity score is below a threshold (default `0.3`), the
   bot replies that it doesn't know, instead of guessing — this is how
   out-of-domain / unanswerable questions are handled.

## Files

- `chatbot.py` — the `FAQChatbot` class (TF-IDF + cosine similarity + threshold).
- `main.py` — console chat loop.
- `app.py` + `templates/index.html` — interactive web interface (Flask).
- `evaluate.py` — a 20-question benchmark (5 direct, 5 paraphrased, 5 noisy/typo,
  5 unanswerable) used to test the bot; none of these phrasings are used for
  training.
- `data/faq.csv` — the FAQ dataset (self-created, modeled on common
  university library policies; not personal data).
- `FAQ_Benchmark_EN.xlsx` — filled-in course benchmark workbook with results.

## Running it

```powershell
python -m pip install -r requirements.txt
```

### Web interface

```powershell
python app.py
```

Then open http://127.0.0.1:5000 in a browser. Type a question or click one
of the suggestion chips / FAQ list entries. Each answer shows which FAQ
entry was matched and its cosine similarity against the threshold.

### Console

```powershell
python main.py
```

Example session:

```
You: When is the library open during the week?
Bot: The library is open Monday through Saturday, from 08:00 to 20:00.
     (matched FAQ F1: "When is the library open during the week?", similarity=1.00)

You: How many books can I borrow at the same time?
Bot: Students may borrow up to 5 books at the same time.
     (matched FAQ F7: "How many books can I borrow at the same time?", similarity=1.00)

You: what is the weather today
Bot: Sorry, I don't have information about that in the library FAQ.
     (best similarity=0.00, below threshold=0.3)
```

To run the full 20-question benchmark instead of chatting interactively:

```powershell
python evaluate.py
```

## Evaluation & known failure (required by the assignment)

Running `evaluate.py` gives (see `FAQ_Benchmark_EN.xlsx` for the full table):

| Group        | Correct |
|--------------|---------|
| Direct       | 5 / 5   |
| Paraphrased  | 3 / 5   |
| Noisy (typos)| 2 / 5   |
| Unanswerable | 2 / 5   |

**Documented failure:** `K1` — *"wen is te libary opn durin the wek?"* gets
a similarity score of **0.00** and the bot falls back to "I don't know",
even though this is just a typo-heavy version of a question the bot answers
correctly. Word-level TF-IDF represents a sentence as a bag of exact tokens;
since "wen", "te", "libary" and "opn" never appear in the training
vocabulary, the query vector shares no dimensions with the FAQ's vector, so
cosine similarity is exactly 0.

A second, different failure: `N1` — *"Will the library have extended
opening hours during the exam period?"* scores **0.50** and is (wrongly)
answered with the loan-period FAQ ("The standard loan period is 21 days."),
purely because it shares the single word *"period"* with that FAQ's
phrasing ("maximum **period** for borrowing a book"/"loan **period**"),
even though the question is actually about exam-time opening hours and
isn't covered by the FAQ at all. This shows the opposite failure mode:
high lexical overlap on an incidental shared word, without any matching
*meaning*.

**What we would change:** replace or augment the word-level TF-IDF features
with character n-gram TF-IDF (`analyzer="char_wb"`), which represents
"libary" and "library" with overlapping substrings and would make `K1`
recoverable; typo robustness and semantic (paraphrase) robustness are
somewhat separate problems, so a stronger long-term fix for both is to
swap TF-IDF for pretrained sentence embeddings (e.g.
`sentence-transformers`) and use embedding cosine similarity instead, at
the cost of losing exact keyword-matching transparency and adding a model
dependency. The `N1` failure also suggests weighting rare/distinctive words
more than common ones already helps (that's what the IDF term is for), but
a single short, generic shared word can still tip the balance — a semantic
embedding model would judge "exam period" and "loan period" as dissimilar
even though they share a token.

## Data source

All FAQ content in `data/faq.csv` was self-created for this assignment,
modeled loosely on common/generic university library policies. It contains
no personal data.
