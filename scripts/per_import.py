"""Import the Agipi retirement statement into allot through its HTTP API.

Usage: python scripts/per_import.py [--write] [--url URL] [--password PW]
Dry run by default.
"""

import argparse
import http.cookiejar
import json
import urllib.error
import urllib.request

ENVELOPE = "PER-AGIPI-C"
FUNDS = {
    "EURO": ("AGIPI-EURO-CROISSANCE", "Agipi Euro Croissance"),
    "EMER": ("0P0000SXFB.F", "Agipi Actions Emergents"),
    "EUROPE": ("0P00000K4W.F", "Agipi Actions Europe"),
    "MONDE": ("0P00000EXU.F", "Agipi Actions Monde"),
    "GT": ("0P0000I4A5.F", "Agipi Grandes Tendances"),
    "INNO": ("AGIPI-INNOVATION", "Agipi Innovation"),
    "MD": ("0P0000I4A4.F", "Agipi Monde Durable"),
}

# (fund, value date, signed quantity, signed amount); amount None = free shares.
ROWS = [
    # Versement initial du 12/09/2024
    ("EURO", "2024-09-16", 5.28132, 298.50),
    ("EMER", "2024-09-13", 2.88322, 298.50),
    ("EUROPE", "2024-09-13", 20.64315, 597.00),
    ("MONDE", "2024-09-13", 9.93014, 597.00),
    ("GT", "2024-09-13", 4.23524, 447.75),
    ("INNO", "2024-09-13", 25.29661, 298.50),
    ("MD", "2024-09-13", 2.32682, 447.75),
    # Sécurisation du 13/10/2024
    ("EURO", "2024-10-16", 0.17560, 9.93),
    ("EMER", "2024-10-14", -0.15921, -18.04),
    ("EUROPE", "2024-10-14", 0.45915, 13.43),
    ("MONDE", "2024-10-14", -0.07425, -4.65),
    ("GT", "2024-10-14", -0.05044, -5.58),
    ("INNO", "2024-10-14", 1.05978, 12.41),
    ("MD", "2024-10-14", -0.03709, -7.50),
    # Distribution Euro Croissance 2024
    ("EURO", "2024-12-31", 0.04188, None),
    # Remplacement de convention du 19/01/2025
    ("EURO", "2025-01-24", 0.10607, 5.99),
    ("EMER", "2025-01-21", -0.16465, -18.21),
    ("EUROPE", "2025-01-20", 7.96436, 232.40),
    ("MONDE", "2025-01-20", 2.93891, 194.85),
    ("GT", "2025-01-21", 0.65378, 76.44),
    ("INNO", "2025-01-20", -26.26775, -303.92),
    ("MD", "2025-01-20", -0.91141, -187.55),
    # Sécurisation du 13/04/2025
    ("EMER", "2025-04-15", -0.07752, -7.63),
    ("EUROPE", "2025-04-14", -1.99519, -53.95),
    ("MONDE", "2025-04-14", 0.41892, 23.20),
    ("GT", "2025-04-14", 0.34701, 32.65),
    ("MD", "2025-04-14", 0.03305, 5.73),
    # Sécurisation du 12/10/2025
    ("EMER", "2025-10-14", -0.18070, -22.02),
    ("EUROPE", "2025-10-13", 0.82386, 24.79),
    ("MONDE", "2025-10-13", 0.21555, 13.47),
    ("GT", "2025-10-13", -0.06631, -7.25),
    ("MD", "2025-10-13", -0.04379, -8.99),
    # Versement du 12/11/2025
    ("EURO", "2025-11-14", 0.85103, 48.50),
    ("EMER", "2025-11-14", 0.34362, 43.65),
    ("EUROPE", "2025-11-13", 4.24061, 130.95),
    ("MONDE", "2025-11-13", 2.09118, 130.95),
    ("GT", "2025-11-13", 0.80004, 87.30),
    ("MD", "2025-11-13", 0.21264, 43.65),
    # Versement du 05/12/2025
    ("EURO", "2025-12-12", 4.99825, 285.00),
    ("EMER", "2025-12-09", 2.03345, 256.50),
    ("EUROPE", "2025-12-08", 24.97566, 769.50),
    ("MONDE", "2025-12-08", 12.18720, 769.50),
    ("GT", "2025-12-08", 4.65222, 513.00),
    ("MD", "2025-12-08", 1.24824, 256.50),
    # Distribution Euro Croissance 2025
    ("EURO", "2025-12-31", 0.18155, None),
    # Sécurisation du 12/04/2026
    ("EMER", "2026-04-14", -0.54153, -77.46),
    ("EUROPE", "2026-04-13", -1.06392, -33.62),
    ("MONDE", "2026-04-13", 1.12871, 69.28),
    ("GT", "2026-04-13", 0.47043, 50.28),
    ("MD", "2026-04-13", -0.03999, -8.48),
    # Sécurisation du 11/10/2026
    ("EURO", "2026-10-16", 1.03735, 58.88),
    ("EMER", "2026-10-13", -0.11515, -18.67),
    ("EUROPE", "2026-10-12", 1.76015, 59.37),
    ("MONDE", "2026-10-12", -0.72481, -50.28),
    ("GT", "2026-10-12", -0.22512, -27.06),
    ("MD", "2026-10-12", -0.09203, -22.24),
]


def transactions():
    out = []
    for fund, date, qty, amount in sorted(ROWS, key=lambda r: r[1]):
        symbol = FUNDS[fund][0]
        price = 0.01 if amount is None else round(abs(amount) / abs(qty), 6)
        out.append(
            {
                "symbol": symbol,
                "date": date,
                "side": "buy" if qty > 0 else "sell",
                "quantity": abs(qty),
                "unit_price": price,
                "fees": 0,
            }
        )
    return out


def call(opener, url, method="GET", body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    # Cloudflare rejects urllib's default User-Agent with error 1010.
    req.add_header("User-Agent", "allot-per-import/1.0")
    try:
        with opener.open(req) as resp:
            raw = resp.read()
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--url", default="http://127.0.0.1:8000")
    ap.add_argument("--password", default="")
    args = ap.parse_args()

    txs = transactions()
    held = {}
    for t in txs:
        sign = 1 if t["side"] == "buy" else -1
        held[t["symbol"]] = held.get(t["symbol"], 0) + sign * t["quantity"]
        print(f"{t['date']}  {t['side']:4}  {t['symbol']:22} {t['quantity']:>10.5f} x {t['unit_price']:>10.4f}")
    print(f"\n{len(txs)} transactions. Final quantities:")
    for symbol, q in held.items():
        print(f"  {symbol:22} {q:.5f}")
        assert q > -1e-9, f"{symbol} goes negative"

    if not args.write:
        print("\nDry run, nothing sent. Add --write to insert.")
        return

    base = args.url.rstrip("/")
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
    )
    if args.password:
        status, body = call(opener, base + "/login", "POST", {"password": args.password})
        assert status == 204, (status, body)

    for symbol, label in FUNDS.values():
        status, body = call(opener, base + f"/transactions?symbol={symbol}")
        if status == 200 and body:
            raise SystemExit(f"{symbol} already has {len(body)} transactions, stopping to avoid duplicates.")
    for symbol, label in FUNDS.values():
        status, body = call(
            opener,
            base + "/assets",
            "POST",
            {"symbol": symbol, "label": label, "envelope": ENVELOPE, "currency": "EUR", "by_amount": True},
        )
        print(f"asset {symbol}: {status}")
        if status not in (201, 409):
            raise SystemExit(body)
    for t in txs:
        status, body = call(opener, base + "/transactions", "POST", t)
        if status != 201:
            raise SystemExit(f"Failed on {t}: {status} {body}")
    print(f"Inserted {len(txs)} transactions.")


if __name__ == "__main__":
    main()
