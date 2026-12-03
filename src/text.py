import re

def clean(text):
    text = text.replace("ﬁ", "fi").replace("ﬂ", "fl")
    text = re.sub(r"-\n(\w)", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

STOP_WORDS = {"the", "a", "an", "is", "are", "of", "to", "in", "and",
              "or", "for", "on", "it", "this", "that", "with", "as", "by", "be", "we"}

def tokenize(text):
    text = text.lower()
    words = re.findall(r"[a-z0-9]+", text)
    return [w for w in words if w not in STOP_WORDS and len(w) > 1]
