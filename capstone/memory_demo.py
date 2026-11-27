"""Step 4 · Demo: a note that lasts between two chats.

    python memory_demo.py

Chat 1: the customer states a preference, and the agent saves one line in memory/<user id>.md.
Chat 2: a NEW agent with an empty conversation. When the same customer is identified, their notes are placed in the
instructions, and the agent acts on the preference without being told again.
"""
import pathlib
import shutil

from step4_memory import Agent
from store import Store

NOTES = pathlib.Path(__file__).parent / "memory"
EMAIL, USER, ORDER = "raj.sanchez2046@example.com", "raj_sanchez_2970", "#W7736708"

CHAT_1 = [f"Hi, my e-mail is {EMAIL}.",
          "No request today. Just note for the future: whenever I return something, I want the refund on my gift card, not on my credit card."]
CHAT_2 = [f"Hello, it's me again: {EMAIL}.",
          f"I'd like to return the notebook from order {ORDER}. What happens with the refund?"]


def chat(title: str, lines: list[str]) -> None:
    print(f"\n{'=' * 20} {title} {'=' * 20}")
    agent = Agent(Store(), verbose=True, notes=str(NOTES))        # a new agent: an empty conversation
    for text in lines:
        print(f"\ncustomer> {text}")
        print(f"\nagent> {agent.reply(text)}")


if __name__ == "__main__":
    shutil.rmtree(NOTES, ignore_errors=True)                      # start with no notes at all
    chat("CHAT 1 · Monday", CHAT_1)
    print(f"\n--- the notes file memory/{USER}.md now holds ---\n{(NOTES / (USER + '.md')).read_text() if (NOTES / (USER + '.md')).exists() else '(nothing was saved)'}")
    chat("CHAT 2 · Thursday, a new conversation", CHAT_2)
