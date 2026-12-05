import math
from collections import defaultdict

from src.text import tokenize

K1 = 1.5
B = 0.75

def idf(word,index, num_pages):
    df = len(index.get(word, {}))
    return math.log((num_pages - df + 0.5) / (df + 0.5) + 1)

def search(query,index, doc_lengths, average_length, top_k = 10):
    scores = defaultdict(float)
    num_pages = len(doc_lengths)
    for word in tokenize(query):
        if word not in index:
            continue
        word_idf = idf(word, index, num_pages)
        for page_id, tf in index[word].items():
            length_ratio = doc_lengths[page_id] / average_length
            denominator = tf + K1 * (1 - B + B * length_ratio)
            scores[page_id] += word_idf * tf * (K1 + 1) / denominator
    ranked = sorted(scores.items(),key=lambda item: item[1], reverse=True)

    return ranked[:top_k]
