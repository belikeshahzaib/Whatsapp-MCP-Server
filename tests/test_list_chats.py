
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import list_chats

chats = list_chats()

for chat in chats:
    print(chat)