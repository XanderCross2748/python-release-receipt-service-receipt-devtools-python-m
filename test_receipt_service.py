import json

from receipt_service import ReleaseReceipt, receipt_payload, send_release_receipt


def test_receipt_requires_passing_build():
    receipt = ReleaseReceipt("dev@example.com", "o-1", "api", "failed")
    try:
        receipt_payload(receipt)
    except ValueError as exc:
        assert "passing build" in str(exc)
    else:
        raise AssertionError("failed builds must not produce receipts")


def test_send_returns_message_id_and_uses_post():
    seen = {}

    class Response:
        status = 200

        def read(self):
            return json.dumps({"ok": True, "data": {"message_id": "msg-7"}}).encode()

    def opener(request):
        seen.update(method=request.method, auth=request.headers["Authorization"], body=json.loads(request.data))
        return Response()

    from receipt_service import InfraiClient

    receipt = ReleaseReceipt("dev@example.com", "o-7", "api", "passed")
    assert send_release_receipt(receipt, InfraiClient("env-key", opener)) == "msg-7"
    assert seen["method"] == "POST"
    assert seen["body"]["to"] == "dev@example.com"
    assert "Build: passed." in seen["body"]["body"]
    assert "text" not in seen["body"]
