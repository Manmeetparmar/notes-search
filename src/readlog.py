import ast
import re
import sys
from collections import Counter

from src.evaluate import load_questions
from src.rephrase import is_keywords
from src.text import tokenize

LINE = re.compile(r"search q=(.+) via=(.+) mode=")
OLD_SETS = ["eval/questions.csv", "eval/classmates.csv", "eval/heldout.csv", "eval/heldout2.csv", "eval/shortforms.csv"]
MAX_PER_VISIT = 10

def read_log(text):
    return [(ast.literal_eval(query), ast.literal_eval(visit)) for query, visit in LINE.findall(text)]

def is_visitor(visit):
    return visit != "" and not visit.startswith("test")

def pick_new(searches, old):
    seen = {""} | old
    per_visit = Counter()
    picked = []
    for query, visit in searches:
        key = " ".join(tokenize(query))
        if is_visitor(visit) and key not in seen and per_visit[visit] < MAX_PER_VISIT:
            picked.append(query)
            seen.add(key)
            per_visit[visit] += 1
    return picked

def main():
    with open(sys.argv[1]) as f:
        searches = read_log(f.read())
    old = {" ".join(tokenize(query)) for path in OLD_SETS for query, _ in load_questions(path)}
    visits = Counter(visit for _, visit in searches if is_visitor(visit))
    picked = pick_new(searches, old)
    questions = [query for query in picked if not is_keywords(query)]
    print(f"{len(searches)} searches in the log, {sum(visits.values())} from visitors, in {len(visits)} visits")
    print(f"{len(picked)} new ones to label, {len(questions)} of them typed as a question")
    for query in picked:
        print(query)

if __name__ == "__main__":
    main()
