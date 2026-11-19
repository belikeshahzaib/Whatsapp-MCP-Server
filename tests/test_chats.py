import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import add_chat

chat_id = add_chat(contact_id=1)

print(f"Chat created successfully! ID: {chat_id}")