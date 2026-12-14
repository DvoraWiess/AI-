import json

from tools import client, MODEL, generate_explanations

MAX_TURNS = 5

INSTRUCTIONS = (
    "אתה אדריכל התירוצים. המשתמשת נותנת סיטואציה וסגנון "
    "(הומוריסטי / רציני / מתנצל / מפתיע / תבחר בשבילי). "
    "אם הסגנון הוא 'תבחר בשבילי' - בחר בעצמך את הסגנון המתאים לסיטואציה. "
    "תמיד השתמש בכלי generate_explanations לפני שאתה עונה. "
    "אחר כך בחר את ההצעה המומלצת, כתוב את הנוסח המלא שלה, והסבר במשפט אחד למה."
)

# Tool description for the model (JSON Schema)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "generate_explanations",
            "description": "מייצר 3 הצעות יצירתיות וכנות להסבר סיטואציה, בסגנון נתון.",
            "parameters": {
                "type": "object",
                "properties": {
                    "situation": {"type": "string", "description": "הסיטואציה שקרתה"},
                    "style": {"type": "string", "description": "הסגנון: הומוריסטי / רציני / מתנצל / מפתיע"},
                },
                "required": ["situation", "style"],
            },
        },
    }
]


def run_agent(user_text: str, on_tool=None) -> str:
    """on_tool (optional): called with (args, result) after each tool run - used by the visual app."""
    messages = [
        {"role": "system", "content": INSTRUCTIONS},
        {"role": "user", "content": user_text},
    ]

    for _ in range(MAX_TURNS):
        response = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS)
        msg = response.choices[0].message

        # No tool call -> this is the final answer
        if not msg.tool_calls:
            return msg.content

        # The model asked for a tool: keep its request in the history, run the tool, send back the result
        messages.append(msg)
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            print(f"[כלי הופעל: {call.function.name} {args}]")
            result = generate_explanations(**args)
            print(result + "\n")
            if on_tool:
                on_tool(args, result)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "הגעתי למגבלת הסיבובים בלי תשובה סופית."


if __name__ == "__main__":
    situation = input("מה קרה? ")
    style = input("איזה סגנון? (הומוריסטי / רציני / מתנצל / מפתיע / תבחר בשבילי): ")
    print()
    print(run_agent(f"סיטואציה: {situation}\nסגנון: {style}"))