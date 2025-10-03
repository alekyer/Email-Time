from __future__ import annotations

import os
import json
import datetime as dt
from typing import List, Dict, Optional

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

class GmailClient:
    """
    Tiny wrapper around Gmail API for listing recent inbox threads/messages.
    Stores OAuth token in ./token.json
    """
    def __init__(self, client_secret_file: str = "client_secret.json", token_file: str = "token.json") -> None:
        self.client_secret_file = client_secret_file
        self.token_file = token_file
        self.creds: Optional[Credentials] = None
        self.svc = None

    def ensure_authenticated(self) -> None:
        if self.creds and self.creds.valid:
            return

        creds = None
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # Try refresh
                try:
                    creds.refresh_request = None  # the library handles request internally
                    creds.refresh(None)
                except Exception:
                    creds = None

            if not creds or not creds.valid:
                # Localhost loopback with system browser (Desktop app type)
                flow = InstalledAppFlow.from_client_secrets_file(self.client_secret_file, SCOPES)
                creds = flow.run_local_server(port=0)

            with open(self.token_file, "w", encoding="utf-8") as f:
                f.write(creds.to_json())

        self.creds = creds
        self.svc = build("gmail", "v1", credentials=self.creds, cache_discovery=False)

    def list_messages(self, max_results: int = 15, query: str = "in:inbox") -> List[Dict]:
        """
        Returns simplified dicts with id, threadId, from, subject, date, snippet.
        """
        self.ensure_authenticated()

        resp = self.svc.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
        ids = resp.get("messages", [])
        results: List[Dict] = []

        for m in ids:
            msg = self.svc.users().messages().get(
                userId="me",
                id=m["id"],
                format="metadata",
                metadataHeaders=["From", "Subject", "Date"]
            ).execute()

            headers = {h["name"].lower(): h["value"] for h in msg.get("payload", {}).get("headers", [])}
            results.append({
                "id": msg.get("id"),
                "threadId": msg.get("threadId"),
                "from": headers.get("from", "(unknown)"),
                "subject": headers.get("subject", "(no subject)"),
                "date": headers.get("date", ""),
                "snippet": msg.get("snippet", "").replace("\n", " ").strip()
            })

        # Sort newest first by internalDate if available; else leave order
        try:
            def keyer(x):
                return int(x.get("internalDate", "0"))
        except Exception:
            keyer = None

        return results
