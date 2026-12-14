import tools  # first: loads .env and the Windows certificate store (NetFree) before the SDK connects
from agents import Agent, Runner, function_tool

from agent_api import INSTRUCTIONS  # same instructions as the API version


@function_tool
def generate_explanations(situation: str, style: str) -> str:
    """מייצר 3 הצעות יצירתיות וכנות להסבר סיטואציה, בסגנון נתון.

    Args:
        situation: הסיטואציה שקרתה
        style: הסגנון: הומוריסטי / רציני / מתנצל / מפתיע
    """
    print(f"[כלי הופעל: generate_explanations {{'situation': '{situation}', 'style': '{style}'}}]")
    result = tools.generate_explanations(situation, style)
    print(result + "\n")
    return result


agent = Agent(
    name="Excuse Architect",
    instructions=INSTRUCTIONS,
    tools=[generate_explanations],
    model=tools.MODEL,
)


if __name__ == "__main__":
    situation = input("מה קרה? ")
    style = input("איזה סגנון? (הומוריסטי / רציני / מתנצל / מפתיע / תבחר בשבילי): ")
    print()
    result = Runner.run_sync(agent, f"סיטואציה: {situation}\nסגנון: {style}", max_turns=5)
    print(result.final_output)
