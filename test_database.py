import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.repository import add_contact

contact_id = add_contact("Ali", "923341164584")
print(f"Contact inserted successfully! ID {contact_id}")

