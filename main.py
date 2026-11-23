"""Console interface for the University Library FAQ chatbot."""

import os

from chatbot import FAQChatbot

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "faq.csv")


def main():
    bot = FAQChatbot(DATA_PATH)
    print("University Library FAQ Chatbot (type 'quit' to exit)")
    print("-" * 55)

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"quit", "exit"}:
            print("Bot: Goodbye!")
            break

        answer, match, score = bot.answer(user_input)
        print(f"Bot: {answer}")
        if match:
            print(f"     (matched FAQ {match.id}: \"{match.question}\", similarity={score:.2f})")
        else:
            print(f"     (best similarity={score:.2f}, below threshold={bot.threshold})")


if __name__ == "__main__":
    main()
