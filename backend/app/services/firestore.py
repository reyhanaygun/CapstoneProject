from typing import Optional, Any
import json
import firebase_admin
from firebase_admin import credentials, firestore

from ..core.config import settings

_app: Optional[Any] = None


def _init_firebase_if_needed() -> None:
    global _app
    if _app is not None:
        return

    cred: Optional[credentials.Certificate] = None

    if settings.firebase_service_account_json:
        data = json.loads(settings.firebase_service_account_json)
        cred = credentials.Certificate(data)
    elif settings.firebase_project_id and settings.firebase_client_email and settings.firebase_private_key:
        service_account_info = {
            "type": "service_account",
            "project_id": settings.firebase_project_id,
            "private_key_id": "dummy",  # not used by admin SDK validation
            "private_key": settings.firebase_private_key,
            "client_email": settings.firebase_client_email,
            "client_id": "dummy",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": f"https://www.googleapis.com/robot/v1/metadata/x509/{settings.firebase_client_email}",
        }
        cred = credentials.Certificate(service_account_info)
    else:
        raise RuntimeError("Firebase service account credentials are not configured")

    _app = firebase_admin.initialize_app(cred)


def get_firestore_client() -> firestore.Client:
    _init_firebase_if_needed()
    return firestore.client()
