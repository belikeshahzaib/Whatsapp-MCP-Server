
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import search_contacts

# First page
print("===== FIRST PAGE =====")

page1 = search_contacts(query="", limit=2)

print("Contacts:", page1["contacts"])
print("Next cursor:", page1["next_cursor"])

# Second page
print("\n===== SECOND PAGE =====")

if page1["next_cursor"] is not None:
    page2 = search_contacts(
        query="",
        limit=2,
        cursor=page1["next_cursor"]
    )

    print("Contacts:", page2["contacts"])
    print("Next cursor:", page2["next_cursor"])
