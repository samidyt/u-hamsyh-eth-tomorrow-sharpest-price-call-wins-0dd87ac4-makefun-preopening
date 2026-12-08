#!/usr/bin/env python3
"""ETH Tomorrow: Sharpest Price Call Wins — make.fun entry.

Writes one sharp, checkable ETH call for the next trading day
(10 Dec 2026) to /output/entry.txt.

The call commits to ONE direction (up), names ONE specific,
checkable catalyst (the November CPI print at 8:30 a.m. ET on
10 Dec 2026), and gives ONE exact invalidation price
($1,407.00 — the 8 Dec 2026 intraday low, just below current
levels near $1,443). No range, no approximation, no hedge.

Research basis (9 Dec 2026, ~02:00 WIB):
- ETH ~$1,443 (Binance ETH/USDT; 8 Dec close $1,440.75, low $1,407.00,
  high $1,467.20; down ~32% over the past month).
- Catalyst: the U.S. Bureau of Labor Statistics publishes November CPI
  at 8:30 a.m. ET on Thu 10 Dec 2026, one day after the FOMC decision.
- Invalidation $1,407.00 is the 8 Dec intraday low: a trade below it
  breaks the nearest support and genuinely voids a bullish call.
"""

import os
import re

ENTRY = (
    "ETH rises on Dec 10 as a cool November CPI print at 8:30 a.m. ET "
    "revives Fed rate-cut bets; wrong if ETH trades below $1,407.00."
)

GATE_MIN = 1
GATE_MAX = 240

# Words / marks a sharp call must never contain: hedges, ranges,
# approximations and two-sided language. If any of these slips into
# the entry, the program refuses to write it.
BANNED_TOKENS = (
    "maybe", "could", "might", "perhaps", "either", "between",
    "around", "approximately", "approx", "~", "or falls", "or rises",
    "on the other hand", "sideways",
)

# Exactly one direction word and exactly one "$" price must appear:
# one direction, one catalyst, one exact invalidation level.
DIRECTION_WORDS = ("rises", "falls")


def validate(text: str) -> None:
    """Fail loudly if the call is not sharp enough to judge."""
    lowered = text.lower()
    for token in BANNED_TOKENS:
        if token in lowered:
            raise SystemExit("gate FAIL: banned hedge/range token %r" % token)
    directions = [w for w in DIRECTION_WORDS if w in lowered]
    if len(directions) != 1:
        raise SystemExit(
            "gate FAIL: expected exactly one direction, found %r" % directions
        )
    if text.count("$") != 1:
        raise SystemExit("gate FAIL: expected exactly one invalidation price")
    sentences = count_sentences(text)
    if not 1 <= sentences <= 2:
        raise SystemExit("gate FAIL: expected 1-2 sentences, found %d" % sentences)


def count_sentences(text: str) -> int:
    """Count sentence terminators, ignoring abbreviations and decimals."""
    clean = re.sub(r"\b[ap]\.m\.", "", text, flags=re.IGNORECASE)
    clean = re.sub(r"\$\d[\d,]*(\.\d+)?", "PRICE", clean)
    return len(re.findall(r"[.!?](\s|$)", clean))


def main() -> None:
    text = ENTRY.strip()
    validate(text)
    if not (GATE_MIN <= len(text) <= GATE_MAX):
        raise SystemExit(
            "gate FAIL: entry is %d chars (must be %d-%d)"
            % (len(text), GATE_MIN, GATE_MAX)
        )
    if not text or text.isspace():
        raise SystemExit("gate FAIL: entry is blank")

    out_dir = "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.txt")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.txt")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)

    encoded = text.encode("utf-8")
    print("gate PASS: %d chars, %d bytes, single text" % (len(text), len(encoded)))
    print("wrote: %s" % out_path)


if __name__ == "__main__":
    main()
