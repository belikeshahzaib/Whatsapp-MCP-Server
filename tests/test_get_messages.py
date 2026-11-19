import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import get_messages

messages = get_messages(chat_id=101)

for message in messages:
    print(message)