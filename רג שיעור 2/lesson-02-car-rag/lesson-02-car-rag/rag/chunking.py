"""Splits documents into chunks. Each chunk keeps its own text and a copy of the document's metadata."""
from dataclasses import dataclass

from rag.loader import Doc


@dataclass
class Chunk:
    id: str          
    doc_id: str
    text: str         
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
    """One chunk per "## " section, each starting with a heading path line."""
    title = None
    sections: list[tuple[str | None, list[str]]] = []
    heading: str | None = None          # None = text before the first "## "
    lines: list[str] = []

    for line in doc.text.splitlines():
        if line.startswith("## "):
            sections.append((heading, lines))
            heading, lines = line[3:].strip(), []
        elif line.startswith("# "):
            if title is None:
                title = line[2:].strip()    # skip the title line, keep its text
        else:
            lines.append(line)
    sections.append((heading, lines))

    if title is None:
        title = getattr(doc, "title", None) or doc.meta.get("title") or doc.id

    chunks = []
    for heading, lines in sections:
        body = "\n".join(lines).strip()
        if heading is None and not body:
            continue                        # no empty preamble chunk

        path = title if heading is None else f"{title} › {heading}"
        text = f"{path}\n{body}" if body else path

        meta = dict(doc.meta)
        if heading is not None:
            meta["section"] = heading

        chunks.append(Chunk(f"{doc.id}#{len(chunks)}", doc.id, text, meta))
    return chunks
