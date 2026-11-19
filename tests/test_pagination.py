
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import get_messages

# First page
print("===== FIRST PAGE =====")

page1 = get_messages(chat_id=1, limit=2)

print("Messages:", page1["messages"])
print("Next cursor:", page1["next_cursor"])

# Second page
print("\n===== SECOND PAGE =====")

if page1["next_cursor"] is not None:
    page2 = get_messages(
        chat_id=1,
        limit=2,
        cursor=page1["next_cursor"]
    )

    print("Messages:", page2["messages"])
    print("Next cursor:", page2["next_cursor"])
