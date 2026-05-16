"""
Naive Bayes spam classifier — implemented from scratch.
No ML libraries used.
"""

import math
import random
import re
import string
import sys

MESSAGES = [
    ("win money now", "spam"),
    ("free prize", "spam"),
    ("click now", "spam"),
    ("claim your free prize today", "spam"),
    ("you won a lottery", "spam"),
    ("cheap loans available now", "spam"),
    ("urgent winner click here", "spam"),
    ("get rich quick guaranteed", "spam"),
    ("limited offer act fast", "spam"),
    ("free money no work", "spam"),
    ("hello friend", "not_spam"),
    ("let's meet tomorrow", "not_spam"),
    ("are you coming", "not_spam"),
    ("lunch at noon today", "not_spam"),
    ("please review the document", "not_spam"),
    ("see you at the meeting", "not_spam"),
    ("happy birthday have a great day", "not_spam"),
    ("project deadline is friday", "not_spam"),
    ("thanks for your help", "not_spam"),
    ("can we reschedule the call", "not_spam"),
]


def preprocess(text):
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    return re.findall(r"[a-z]+", text)


def train(dataset):
    class_counts = {}
    word_counts = {}
    total_words = {}
    vocab = set()

    for text, label in dataset:
        class_counts[label] = class_counts.get(label, 0) + 1
        word_counts.setdefault(label, {})
        total_words.setdefault(label, 0)
        for word in preprocess(text):
            word_counts[label][word] = word_counts[label].get(word, 0) + 1
            total_words[label] += 1
            vocab.add(word)

    total_docs = sum(class_counts.values())
    priors = {label: count / total_docs for label, count in class_counts.items()}

    return {
        "priors": priors,
        "word_counts": word_counts,
        "total_words": total_words,
        "vocab_size": len(vocab),
    }


def log_probability(message, label, model):
    log_p = math.log(model["priors"][label])
    total = model["total_words"][label]
    v = model["vocab_size"]
    counts = model["word_counts"][label]
    for word in preprocess(message):
        # Laplace smoothing: (count + 1) / (total + V)
        log_p += math.log((counts.get(word, 0) + 1) / (total + v))
    return log_p


def predict(message, model, verbose=False):
    scores = {label: log_probability(message, label, model) for label in model["priors"]}
    best = max(scores, key=scores.get)
    if verbose:
        print(f"Message: {message}")
        for label, score in scores.items():
            print(f"  log_{label}: {score:.2f}")
        print(f"Prediction: {'Spam' if best == 'spam' else 'Not Spam'}")
    return best


def train_test_split(data, train_ratio=0.8, seed=42):
    rng = random.Random(seed)
    shuffled = data[:]
    rng.shuffle(shuffled)
    cut = int(len(shuffled) * train_ratio)
    return shuffled[:cut], shuffled[cut:]


def accuracy(model, test_set):
    if not test_set:
        return 0.0
    correct = sum(1 for text, label in test_set if predict(text, model) == label)
    return correct / len(test_set)


def confusion_matrix(model, test_set):
    matrix = {"spam": {"spam": 0, "not_spam": 0},
              "not_spam": {"spam": 0, "not_spam": 0}}
    for text, actual in test_set:
        predicted = predict(text, model)
        matrix[actual][predicted] += 1
    return matrix


def print_confusion(matrix):
    print("Confusion matrix (rows=actual, cols=predicted):")
    print(f"             pred_spam  pred_not_spam")
    print(f"actual_spam     {matrix['spam']['spam']:4d}        {matrix['spam']['not_spam']:4d}")
    print(f"actual_not_spam {matrix['not_spam']['spam']:4d}        {matrix['not_spam']['not_spam']:4d}")


def interactive(model):
    print("\nInteractive mode — type a message (or 'quit'):")
    while True:
        try:
            msg = input("> ").strip()
        except EOFError:
            break
        if not msg or msg.lower() == "quit":
            break
        predict(msg, model, verbose=True)


def main():
    train_set, test_set = train_test_split(MESSAGES)
    model = train(train_set)

    print(f"Training samples: {len(train_set)}")
    print(f"Testing  samples: {len(test_set)}")
    print(f"Vocabulary size : {model['vocab_size']}")
    print(f"Priors          : {model['priors']}\n")

    # Demo prediction
    predict("free money now", model, verbose=True)
    print()

    acc = accuracy(model, test_set)
    print(f"Test accuracy: {acc:.2%}\n")

    print_confusion(confusion_matrix(model, test_set))

    if "--interactive" in sys.argv or "-i" in sys.argv:
        interactive(model)


if __name__ == "__main__":
    main()
