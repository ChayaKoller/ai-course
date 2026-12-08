"""Splits documents into chunks. Each chunk keeps its own text and a copy of the document's metadata."""
from dataclasses import dataclass

from rag.loader import Doc


@dataclass
class Chunk:
    id: str            # "<doc id>#<number>", e.g. "of-210-city#2"
    doc_id: str
    text: str          # the original text, exactly as it will be shown to the model
    meta: dict


def chunk_fixed(doc: Doc, size: int = 350, overlap: int = 50) -> list[Chunk]:
    """Baseline: cut every `size` characters, with `overlap` characters repeated between neighbours."""
    chunks = []
    step = size - overlap
    for start in range(0, max(len(doc.text), 1), step):
        piece = doc.text[start:start + size]
        if piece.strip():
            chunks.append(Chunk(f"{doc.id}#{len(chunks)}", doc.id, piece, dict(doc.meta)))
        if start + size >= len(doc.text):
            break
    return chunks



def chunk_by_headings(doc: Doc) -> list[Chunk]:
    chunks = []
    heading = None   # הכותרת הנוכחית. None = עדיין לפני ה־## הראשון
    lines = []       # השורות שנאספו לקטע הנוכחי

    def flush():
        """סוגרת את הקטע הנוכחי ומוסיפה אותו לרשימה"""
        body = "\n".join(lines).strip()
        if not body:
            return                      # לא יוצרים קטע ריק
        if heading is None:
            path = doc.title              # רק שם המסמך
        else:
            path = f"{doc.title} › {heading}"  # "שם המסמך › הכותרת"
        meta = dict(doc.meta)           # עותק, כדי לא לשנות את המקור
        if heading is not None:
            meta["section"] = heading
        chunk_id = f"{doc.id}#{len(chunks)}"
        text = f"{path}\n{body}"                      # שורת הכתובת, ירידת שורה, ואז הגוף
        chunks.append(Chunk(chunk_id, doc.id, text, meta))

    for line in doc.text.splitlines():
        if line.startswith("## "):        # מצאנו כותרת חדשה
            flush()                     # סוגרים את הקטע הקודם
            heading = line[3:].strip()  # הטקסט של הכותרת, בלי "## "
            lines = []                  # מתחילים לאסוף מחדש
        elif line.startswith("# "):      # שורת הכותרת הראשית של המסמך
            continue                    # מדלגים עליה
        else:
            lines.append(line)

    flush()                                 # מה חייבים לעשות אחרי הלולאה?
    return chunks