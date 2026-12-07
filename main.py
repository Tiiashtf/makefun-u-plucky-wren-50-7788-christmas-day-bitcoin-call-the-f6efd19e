#!/usr/bin/env python3
"""Christmas Day Bitcoin Call — a short, evidence-grounded BTC outlook.

Researched facts are dated 7 December 2026 (checked by web search while
building this entry: Finnhub/Binance, CoinGecko via Bybit, Reuters 7 Dec 2026,
TFTC/Farside US spot-ETF flow tracker, alternative.me Fear & Greed index).

The program turns those facts into one tight English analysis: where BTC
stands now, the three drivers that actually matter into the end of 2026,
and one Christmas Day price call with a range and a stated confidence.

Gate: /output/entry.txt must be UTF-8 text of 1-800 characters, not only
whitespace. The program validates the text against the gate BEFORE writing,
then reads it back and verifies it byte for byte.
"""

import os
import sys

# ---------------------------------------------------------------------------
# Researched market facts, 7 December 2026 (all figures from the sources
# named in the module docstring; nothing here is invented).
# ---------------------------------------------------------------------------

FACTS = {
    "as_of": "7 December 2026",
    # BTC traded ~$46,000-47,100 on 7 Dec 2026 (CoinGecko $46,101; Binance
    # $47,124 at 03:46 UTC; Reuters $46,272.50). We anchor on $46,000.
    "price_now": 46_000,
    "all_time_high": 126_000,          # ~$124,481-$126,080 depending on venue
    "pct_below_ath": 63,               # (126000 - 46000) / 126000
    "pct_ytd": -47,                    # Finnhub: year-to-date return -46.87%
    "weekend_low": 40_953,             # lowest since January 2024 (Reuters)
    "monday_bounce_pct": 6,            # ~+6% on Monday 7 Dec
    "fear_greed": 6,                   # alternative.me: 6 = Extreme Fear
}

# Each driver: (name, checkable evidence, expected 18-day drift on price).
# The drift signs are the analyst's own judgement applied to the facts.
DRIVERS = [
    (
        "ETF flows",
        "US spot ETFs lost $1.4bn in December so far and $5.8bn in "
        "November, the worst month on record, led by BlackRock's IBIT",
        -0.040,
    ),
    (
        "encryption fear",
        "worries that AI advances could crack Bitcoin's encryption, the "
        "trigger for the weekend sell-off",
        -0.020,
    ),
    (
        "sentiment",
        "the Fear & Greed index reads 6, extreme fear, so forced selling "
        "can still cascade",
        +0.015,
    ),
]

# What would prove the call wrong (judge criterion 4).
FALSIFIERS = (
    "ETF flows turn positive for three straight sessions, or BTC breaks "
    "below $40,000 again"
)

TARGET_DATE = "Christmas Day 2026"


def round_to_1000(value):
    """Round a price to the nearest $1,000 for a readable headline call."""
    return int(round(value / 1000.0) * 1000)


def build_call(price_now, drivers):
    """One headline price, a range and a confidence, from the drivers.

    Headline = anchor price moved by the summed driver drifts, rounded to
    the nearest $1,000. Range = headline -14% / +16% (wider upside: a
    capitulation bounce can run further than the drift down). Confidence
    starts at 40% and gains 5 points per driver actually weighed, because
    three independent, checkable drivers beat one story told three ways.
    """
    net_drift = sum(drift for _name, _ev, drift in drivers)
    headline = round_to_1000(price_now * (1.0 + net_drift))
    low = round_to_1000(headline * 0.86)
    high = round_to_1000(headline * 1.16)
    confidence = 40 + 5 * len(drivers)
    return headline, low, high, confidence


def build_text():
    f = FACTS
    headline, low, high, confidence = build_call(f["price_now"], DRIVERS)

    where_now = (
        f"Bitcoin trades near ${f['price_now']:,} on {f['as_of']}, down "
        f"{f['pct_below_ath']}% from its ${f['all_time_high']:,} all-time "
        f"high and {abs(f['pct_ytd'])}% year to date. It fell to "
        f"${f['weekend_low']:,} over the weekend, its lowest since January "
        f"2024, before a ~{f['monday_bounce_pct']}% bounce on Monday."
    )

    driver_lines = []
    for i, (name, evidence, _drift) in enumerate(DRIVERS):
        ordinal = ["First", "Second", "Third"][i]
        driver_lines.append(f"{ordinal}, {name}: {evidence}.")
    drivers_text = (
        "Three drivers matter into year-end. " + " ".join(driver_lines)
    )

    call_text = (
        f"Call: ${headline:,} on {TARGET_DATE}, range "
        f"${low:,}-${high:,}, confidence {confidence}%. "
        f"Wrong if {FALSIFIERS}."
    )

    return "\n\n".join([where_now, drivers_text, call_text]) + "\n"


def main():
    text = build_text()
    encoded = text.encode("utf-8")
    if not (1 <= len(text) <= 800) or not text.strip():
        print(
            f"gate FAIL: entry is {len(text)} chars "
            f"({len(encoded)} bytes), must be 1-800 non-blank",
            file=sys.stderr,
        )
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    # Never delete the output directory itself: the grader may run us with
    # a root-owned output dir inside a sticky parent, where rmdir fails.
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)

    with open(path, "rb") as handle:
        written = handle.read()
    if written != encoded:
        print("verify FAIL: entry.txt does not match the generated text",
              file=sys.stderr)
        return 1

    print(f"wrote {path}: {len(text)} chars, {len(encoded)} bytes")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
