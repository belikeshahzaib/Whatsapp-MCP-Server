
import hmac
import hashlib

from fastapi.testclient import TestClient
from src.webhook.server import app, APP_SECRET

client = TestClient(app)


def generate_signature(body):
    return "sha256=" + hmac.new(
        APP_SECRET.encode(),
        body,
        hashlib.sha256
    ).hexdigest()


def test_missing_signature():
    response = client.post(
        "/webhook",
        content=b'{"entry":[]}'
    )

    assert response.status_code == 401
    print("Missing signature rejected!")


def test_invalid_json():
    body = b'not-valid-json'

    response = client.post(
        "/webhook",
        content=body,
        headers={
            "X-Hub-Signature-256": generate_signature(body)
        }
    )

    assert response.status_code == 400
    print("Invalid JSON rejected!")


if __name__ == "__main__":
    test_missing_signature()
    test_invalid_json()
