
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.database.repository import search_contacts

results = search_contacts("Ali")

for contact in results:
    print(contact)
