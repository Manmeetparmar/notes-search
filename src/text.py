import re

HEADER = ("Introduction to Algorithms: 6.006 Massachusetts Institute of Technology "
          "Instructors: Erik Demaine, Jason Ku, and Justin Solomon")

def clean(text):
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl")
    text = re.sub(r"-\n(\w)", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    text = text.replace(HEADER, "")
    return text.strip()

def stem(word):
    if len(word) <= 3:
        return word
    if word.endswith("ies") and not word.endswith(("eies", "aies")):
        return word[:-3] + "y"
    if word.endswith("es") and not word.endswith(("aes", "ees", "oes")):
        return word[:-1]
    if word.endswith("s") and not word.endswith(("ss","us")):
        return word[:-1]
    return word

STOP_WORDS = {"the", "a", "an", "is", "are", "of", "to", "in", "and",
              "or", "for", "on", "it", "this", "that", "with", "as", "by", "be", "we"}

def tokenize(text):
    text = text.lower()
    words = re.findall(r"[a-z0-9]+", text)
    return [stem(w) for w in words if w not in STOP_WORDS and len(w) > 1]
