from receipt_service import ReleaseReceipt, client_from_environment, send_release_receipt


def main() -> None:
    recipient = __import__("os").environ.get("RECEIPT_TO")
    if not recipient:
        raise SystemExit("RECEIPT_TO is required")
    receipt = ReleaseReceipt(
        recipient=recipient,
        order_id="order-1042",
        release_name="diagnostics-api",
        build_status="passed",
        diagnostics="schema checks and migration probes passed",
    )
    print(send_release_receipt(receipt, client_from_environment()))


if __name__ == "__main__":
    main()
