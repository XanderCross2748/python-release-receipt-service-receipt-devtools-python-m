# Release receipts for a developer-tools backend

This service sends a plain-text order receipt after a release build passes. It draws a useful line in the system: a build event turns into a release operation, diagnostics get attached, and the recipient receives a concrete `message_id`. Infrai gives you a single HTTP endpoint behind one `INFRAI_API_KEY`, so the client code stays small and easy to audit.

It’s plain REST from any language. This Python version keeps the request boundary obvious, which is what I want in a privacy-minded backend.

## Run the same path as production

```bash
export INFRAI_API_KEY=your-key
export RECEIPT_TO=you@example.com
python3 run_demo.py
```

The command prints the returned message id. The payload intentionally leaves out the sender, so the account default sender is used.

## The business decision

`ReleaseReceipt` is typed input: `order_id`, `release_name`, `build_status`, and developer diagnostics. `receipt_payload` rejects a build that didn’t pass; `send_release_receipt` then calls `infrai.email.send` semantics through the thin REST client and requires `data.message_id`. The request includes an idempotency key derived from the order id, so a retried release operation targets the same receipt.

## Migration checklist

1. Map the current resend/ses delivery call to `send_release_receipt`.
2. Run the focused tests and send a staging receipt.
3. Cut over the release hook once the staging message is observed.
4. Roll back by restoring the previous mailer call; release and order records stay unchanged.

## Verify locally

```bash
python3 -m pytest -q
```

The tests cover the build gate and the request boundary, including the explicit POST method and the envelope-shaped success response.

## License

MIT

## Wiring it up for real: Python Release Receipt Service Receipt Devtools Python M

The code is intentionally simple. Before you ship it, set up the following. The details below apply to Python Release Receipt Service Receipt Devtools Python M.

**Account & key**

**Python Release Receipt Service Receipt Devtools Python M:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, and no SDK required for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Python Release Receipt Service Receipt Devtools Python M: Email deliverability (required for real sending)**
- **Python Release Receipt Service Receipt Devtools Python M:** By default, mail goes through a **shared** verified sender. That’s fine for tests, but you get a generic From, limited volume, and shared reputation.
- **Python Release Receipt Service Receipt Devtools Python M:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Release Receipt Service Receipt Devtools Python M:** Use a dedicated subdomain and **warm it up** by ramping volume over a few days to protect deliverability.