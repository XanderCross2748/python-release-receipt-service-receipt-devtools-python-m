"""Send a release receipt email with a small, typed service boundary."""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

CAPABILITY = "email.send"


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


class InfraiClient:
    def __init__(self, api_key: str, opener: Any = urllib.request.urlopen):
        self.api_key = api_key
        self.opener = opener

    def send_email(self, payload: dict[str, Any], request_id: str) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            "https://api.infrai.cc/v1/email/send",
            data=body,
            method="POST",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Idempotency-Key": request_id,
            },
        )
        for attempt in range(3):
            try:
                response = self.opener(request)
                status = getattr(response, "status", 200)
                envelope = json.loads(response.read().decode("utf-8"))
                if not envelope.get("ok"):
                    error = envelope.get("error", {})
                    raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, status)
                return envelope.get("data", {})
            except urllib.error.HTTPError as exc:
                raw = exc.read().decode("utf-8")
                try:
                    envelope = json.loads(raw)
                except json.JSONDecodeError:
                    if exc.code >= 500 and attempt < 2:
                        time.sleep(2**attempt)
                        continue
                    raise InfraiError("TRANSPORT_ERROR", raw, exc.code) from exc
                if not envelope.get("ok"):
                    error = envelope.get("error", {})
                    if exc.code == 429 and attempt < 2:
                        retry_after = exc.headers.get("Retry-After")
                        time.sleep(float(retry_after) if retry_after else 2**attempt)
                        continue
                    raise InfraiError(error.get("code", "REQUEST_REJECTED"), error, exc.code)
                return envelope.get("data", {})
        raise InfraiError("RETRY_EXHAUSTED", {}, 429)


@dataclass(frozen=True)
class ReleaseReceipt:
    recipient: str
    order_id: str
    release_name: str
    build_status: str
    diagnostics: str = ""


def receipt_payload(receipt: ReleaseReceipt) -> dict[str, str]:
    if receipt.build_status != "passed":
        raise ValueError("receipt is sent only after a passing build")
    detail = receipt.diagnostics or "No developer-facing diagnostics."
    return {
        "to": receipt.recipient,
        "subject": f"Release receipt: {receipt.release_name} ({receipt.order_id})",
        "body": (
            f"Order {receipt.order_id} recorded for release {receipt.release_name}.\n"
            f"Build: {receipt.build_status}.\nDiagnostics: {detail}"
        ),
    }


def send_release_receipt(receipt: ReleaseReceipt, client: InfraiClient) -> str:
    data = client.send_email(receipt_payload(receipt), request_id=f"receipt:{receipt.order_id}")
    message_id = data.get("message_id")
    if not message_id:
        raise InfraiError("MISSING_MESSAGE_ID", data, 200)
    return str(message_id)


def client_from_environment() -> InfraiClient:
    key = os.environ.get("INFRAI_API_KEY")
    if not key:
        raise RuntimeError("INFRAI_API_KEY is required")
    return InfraiClient(key)
