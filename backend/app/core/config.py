import os
from dotenv import load_dotenv
from typing import List

load_dotenv()


def _parse_csv(value: str) -> List[str]:
    if not value:
        return ["*"]
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    allowed_origins: List[str] = _parse_csv(os.getenv("ALLOWED_ORIGINS", "http://localhost:5173"))
    firebase_project_id: str = os.getenv("FIREBASE_PROJECT_ID", "")
    firebase_client_email: str = os.getenv("FIREBASE_CLIENT_EMAIL", "")
    firebase_private_key: str = os.getenv("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n") if os.getenv("FIREBASE_PRIVATE_KEY") else ""
    firebase_service_account_json: str = os.getenv("FIREBASE_SERVICE_ACCOUNT_JSON", "")


settings = Settings()
