import truststore
truststore.inject_into_ssl()  # use the Windows certificate store (needed behind NetFree)

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # loads OPENAI_API_KEY from the .env file into the environment
client = OpenAI()  # reads the key from the OPENAI_API_KEY environment variable
MODEL = "gpt-4o-mini"


def generate_explanations(situation: str, style: str) -> str:
    """Generate 3 creative but honest explanations for a situation, in the given style."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "אתה כותב הסברים יצירתיים אך כנים למצבים יומיומיים. "
                    "אל תמציא עובדות. "
                    "החזר בדיוק 3 הצעות כרשימה ממוספרת (1. 2. 3.)."
                ),
            },
            {"role": "user", "content": f"סיטואציה: {situation}\nסגנון: {style}"},
        ],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print(generate_explanations("איחרתי לפגישה", "הומוריסטי"))