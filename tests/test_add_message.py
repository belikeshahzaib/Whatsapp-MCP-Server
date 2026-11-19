
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import add_message, list_chats

message_id = add_message(
    chat_id=1,
    sender="Ahmad",
    content="Testing automatic timestamp update!"
)

print("Message inserted. ID:", message_id)

print("\nUpdated chats:")
print(list_chats())
