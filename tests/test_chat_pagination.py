
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import list_chats

print("===== FIRST PAGE =====")

page1 = list_chats(limit=2)

print("Chats:", page1["chats"])
print("Next cursor:", page1["next_cursor"])

print("\n===== SECOND PAGE =====")

if page1["next_cursor"] is not None:
    page2 = list_chats(
        limit=2,
        cursor=page1["next_cursor"]
    )

    print("Chats:", page2["chats"])
    print("Next cursor:", page2["next_cursor"])
