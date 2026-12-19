import os
import pickle
import sqlite3
import time
from collections import defaultdict,Counter

from src.text import tokenize
def load_pages(db_path = 'pages.db'):
    conn = sqlite3.connect(db_path)
    rows = conn.execute("SELECT id, text FROM pages").fetchall()
    conn.close()
    return rows

def build_index(pages):
    index = defaultdict(dict)
    doc_lengths = {}
    for page_id,text in pages:
        words = tokenize(text)
        doc_lengths[page_id] = len(words)
        for word,count in Counter(words).items():
            index[word][page_id] = count
    average_length = sum(doc_lengths.values()) / len(doc_lengths)
    return dict(index), doc_lengths, average_length

def save_index(index, doc_lengths, average_length, path = 'index.pkl'):
    with open(path, 'wb') as f:
        pickle.dump({'index': index, 'doc_lengths': doc_lengths, 'average_length': average_length}, f)

def load_index(path = 'index.pkl'):
    with open(path, 'rb') as f:
        data = pickle.load(f)
    return data['index'], data['doc_lengths'], data['average_length']

if __name__ == "__main__":
    start = time.time()
    index, doc_lengths, average_length = build_index(load_pages())
    save_index(index, doc_lengths, average_length)
    size_kb = os.path.getsize('index.pkl') / 1024
    seconds = time.time() - start
    print(f"{len(doc_lengths)} pages, {len(index)} unique words, "f"{average_length:.0f} words per page on average, {size_kb:.0f} KB, {seconds:.2f} s")
