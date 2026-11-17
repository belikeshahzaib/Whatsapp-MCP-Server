import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from database.repository import add_contact

add_contact("Ahmed", "923001111111")
add_contact("Bilal", "923002222222")
add_contact("Zain", "923003333333")

print("Test contacts added!")