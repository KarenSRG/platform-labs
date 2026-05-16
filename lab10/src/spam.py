"""
Simple rule + frequency based spam detector.
No external AI libraries used.
"""

import re
import sys

TRAINING_DATA = [
    ("win money now", "spam"),
    ("free prize click here", "spam"),
    ("you won a lottery claim now", "spam"),
    ("cheap loans no credit check", "spam"),
    ("buy viagra cheap online", "spam"),
    ("urgent winner congratulations", "spam"),
    ("limited offer act now", "spam"),
    ("get rich quick from home", "spam"),
    ("hello how are you", "ham"),
    ("can we meet tomorrow", "ham"),
    ("lunch at noon today", "ham"),
    ("please review the document", "ham"),
    ("see you at the meeting", "ham"),
    ("happy birthday have a great day", "ham"),
    ("project deadline is friday", "ham"),
    ("thanks for your help", "ham"),
]


def tokenize(text):
    return re.findall(r"[a-z]+", text.lower())


def train(data):
    spam_counts, ham_counts = {}, {}
    for text, label in data:
        target = spam_counts if label == "spam" else ham_counts
        for word in tokenize(text):
            target[word] = target.get(word, 0) + 1
    return spam_counts, ham_counts


def score(text, spam_counts, ham_counts):
    spam_total = sum(spam_counts.values()) + 1
    ham_total = sum(ham_counts.values()) + 1
    s_score, h_score = 0.0, 0.0
    for word in tokenize(text):
        s_score += (spam_counts.get(word, 0) + 1) / spam_total
        h_score += (ham_counts.get(word, 0) + 1) / ham_total
    return s_score, h_score


def classify(text, spam_counts, ham_counts):
    s, h = score(text, spam_counts, ham_counts)
    return "Spam" if s > h else "Not spam"


def main():
    spam_counts, ham_counts = train(TRAINING_DATA)

    if len(sys.argv) > 1:
        message = " ".join(sys.argv[1:])
        print(classify(message, spam_counts, ham_counts))
        return

    print("Spam detector (type 'quit' to exit)")
    while True:
        try:
            message = input("> ").strip()
        except EOFError:
            break
        if not message or message.lower() == "quit":
            break
        print(classify(message, spam_counts, ham_counts))


if __name__ == "__main__":
    main()
