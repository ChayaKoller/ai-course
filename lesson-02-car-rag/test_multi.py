"""בונוס 2: פירוק שאלה 12 לשני חיפושים ואיחוד בסבב (round-robin).
להריץ מתוך תיקיית התרגיל (איפה ש־eval_retrieval.py נמצא):
  python test_multi.py
לא צריך מפתח API.
"""
try:
    import truststore  # same SSL fix as in eval_answers.py, in case the embedding model must be downloaded
    truststore.inject_into_ssl()
except ImportError:
    pass

from eval_retrieval import build_index
from rag.search import multi_search, search

QUESTION = "לאיזה רכב חשמלי של החברה יש טווח נסיעה ארוך יותר, ובכמה?"
SUB_QUERIES = ["טווח נסיעה של אופק E5", "טווח נסיעה של אופק E7"]


def show(title, chunks):
    print(f"\n{title}")
    for c in chunks:
        marks = [n for n in ("420 ק״מ", "510 ק״מ") if n in c.text]
        print(f"   {c.id:<28} {' + '.join(marks)}")
    text = "\n".join(c.text for c in chunks)
    ok = "420 ק״מ" in text and "510 ק״מ" in text
    print("   →", "✓ both numbers found" if ok else "✗ missing a number")


index = build_index("headings")

# 1. before: one search on the whole question (what eval_retrieval does)
show("Before: one search, top 3", search(index, QUESTION, "hybrid", 3, current_only=True))

# 2. each sub-query on its own, to see what it finds
for q in SUB_QUERIES:
    show(f"Sub-query: {q}", search(index, q, "hybrid", 3, current_only=True))

# 3. after: decomposition + round-robin merge
show("After: multi_search, top 4", multi_search(index, SUB_QUERIES, top_k=4, current_only=True))
