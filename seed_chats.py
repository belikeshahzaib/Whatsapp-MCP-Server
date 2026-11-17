import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.repository import add_contact, add_chat

test_contacts = [
    ("Hassan", "923004444444"),
    ("Usman", "923005555555"),
    ("Hamza", "923006666666"),
]

for name, phone in test_contacts:
    contact_id = add_contact(name, phone)
    add_chat(contact_id)

print("Test chats created!")