"""מוצא באיזה קטע נמצא טקסט מסוים.
הרצה מתוך תיקיית הפרויקט:
  python find_chunk.py "18.5"
  python find_chunk.py "להזמין גרר"
"""
import sys

from rag.chunking import chunk_fixed
from rag.loader import load_docs

needle = sys.argv[1]
for d in load_docs():
    for c in chunk_fixed(d):
        if needle in c.text:
            print(f"\n=== {c.id} ===")
            print(c.text)
