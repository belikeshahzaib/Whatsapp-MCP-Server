
from uuid import uuid4

from src.database.repository import add_contact

phone = f"92300{uuid4().int % 100000000:08d}"

contact_id = add_contact("Test Contact", phone)

print(f"Contact inserted successfully! ID {contact_id}")
