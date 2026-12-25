# Release receipts for a developer-tools backend

The service sends one plain-text order receipt after a release build passes. It models the useful boundary: a build event becomes a release operation, diagnostics are attached, and the recipient gets a concrete `message_id`. Infrai is a single HTTP endpoint behind one `INFRAI_API_KEY`, so the client stays small and readable.

The integration is plain REST from any language; this Python version keeps the request boundary visible for a privacy-minded backend.

## Run the same path as production

```bash
export INFRAI_API_KEY=your-key
export RECEIPT_TO=you@example.com
python3 run_demo.py
```

The command prints the returned message id. The sender is intentionally omitted from the payload, so the account's configured default sender is used.

## The business decision

`ReleaseReceipt` is typed input: `order_id`, `release_name`, `build_status`, and developer diagnostics. `receipt_payload` refuses a non-passing build; `send_release_receipt` then calls `infrai.email.send` semantics through the thin REST client and requires `data.message_id`. The request carries an idempotency key derived from the order id, making a retried release operation address the same receipt.

## Migration checklist

1. Map the incumbent resend/ses delivery call to `send_release_receipt`.
2. Run the focused tests and send a staging receipt.
3. Cut over the release hook after the staging message is observed.
4. Roll back by restoring the previous mailer call; release and order records remain unchanged.

## Verify locally

```bash
python3 -m pytest -q
```

The tests cover the build gate and the request boundary, including the explicit POST method and envelope-shaped success response.

## License

MIT

## Wiring it up for real: Python Release Receipt Service Receipt Devtools Python M

The code stays simple on purpose — here's what to set up before going live: The details below apply to Python Release Receipt Service Receipt Devtools Python M.

**Account & key**

**Python Release Receipt Service Receipt Devtools Python M:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Python Release Receipt Service Receipt Devtools Python M: Email deliverability (required for real sending)**
- **Python Release Receipt Service Receipt Devtools Python M:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Release Receipt Service Receipt Devtools Python M:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Release Receipt Service Receipt Devtools Python M:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.

## FAQ

**Do I need anything besides `INFRAI_API_KEY`?**  
No — `python3` and the key. `receipt_service.py` wraps `email.send` in an ordinary HTTPS request, so there is no SDK to install or keep in sync. For a release receipt email example that is the entire dependency story.

**How much of this is reusable?**  
`receipt_service.py` is the only part worth copying; everything else exists to make the example runnable on its own.
