"""Answers a question from the retrieved chunks, as a Pydantic object with citations."""
from pydantic import BaseModel, Field

from rag.chunking import Chunk
from openai import OpenAI

MODEL = "gpt-4o-mini"
SYSTEM = """אתה עונה על שאלות של לקוחות חברת הרכב "אופק רכב".
ענה רק על סמך הקטעים שבתוך <chunk>. אל תשתמש בידע כללי.
לכל טענה בתשובה, הוסף ציטוט: מזהה הקטע וציטוט מדויק מתוכו, מילה במילה.
אם הקטעים לא מספיקים כדי לענות, החזר insufficient_context=true, בלי ציטוטים.
ענה בעברית, במשפטים קצרים."""


class Citation(BaseModel):
    chunk_id: str = Field(description="The chunk id, exactly as it appears in <chunk id=...>")
    quote: str = Field(description="An exact quote from that chunk, word for word")


class Answer(BaseModel):
    answer: str
    citations: list[Citation]
    insufficient_context: bool


def build_context(chunks: list[Chunk]) -> str:
    return "\n\n".join(f'<chunk id="{c.id}">\n{c.text}\n</chunk>' for c in chunks)


def ask(question: str, chunks: list[Chunk], client=None) -> tuple[Answer, object]:
    """Returns the parsed Answer and the token usage. Needs OPENAI_API_KEY in the environment."""
    if client is None:
        from openai import OpenAI
        client = OpenAI()
    response = client.chat.completions.parse(
        model=MODEL,
        max_tokens=4000,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"{build_context(chunks)}\n\nשאלה: {question}"},
        ],
        response_format=Answer,
    )
    return response.choices[0].message.parsed, response.usage

def verify_citations(answer: Answer, chunks: list[Chunk]) -> list[Citation]:

    def normalize(s: str) -> str:
        return " ".join(s.split())

    texts = {c.id: normalize(c.text) for c in chunks}

    bad = []
    for cit in answer.citations:
        text = texts.get(cit.chunk_id)
        if text is None or normalize(cit.quote) not in text:
            bad.append(cit)
    return bad
