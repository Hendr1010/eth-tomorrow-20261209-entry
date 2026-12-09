"""ETH Tomorrow: Sharpest Price Call Wins (9 Dec 2026 instance).

Writes one sharp ETH call for the next trading day to /output/entry.txt.

Market data observed at build time, 9 Dec 2026 ~00:15 UTC (07:15 WIB),
all from live public sources checked this morning:
  - ETH ~$1,431 (Finnhub Binance ETH/USDT $1,430.56 at 00:10 UTC;
    CoinGecko-based pages $1,433-1,434 at the same hour).
  - 24h range $1,407 - $1,467 (Finnhub Dec 9 low $1,407, high $1,467.20;
    CoinGlass 24h range $1,406.2 - $1,466.8).
  - ETH is up ~15% from the weekend low (~$1,247) after the 3-5 Dec flush,
    consolidating under the $1,467 Dec 8 high.
  - Catalyst today: the Fed's rate decision, Wed 9 Dec 19:00 UTC
    (14:00 ET), with new projections and the Chair's press conference.

Call logic: long. A dovish Fed decision extends the bounce off the
weekend low. The call is proven wrong if ETH breaks the 24h low, so the
invalidation level is exactly that low: $1,407, below the current price.
"""

import os
import re

# --- Observed market data (USD, 9 Dec 2026 ~00:15 UTC) ---------------------
PRICE_NOW = 1431      # ETH spot, rounded to the dollar
LOW_24H = 1407        # 24h low: Finnhub Dec 9 low $1,407 (Bybit $1,407.44)
HIGH_DEC8 = 1467      # Dec 8 high $1,467.20

# --- The call ---------------------------------------------------------------
# One direction (rises), one catalyst (today's 19:00 UTC Fed decision),
# one exact invalidation price (the 24h low). No target price is named:
# the invalidation level must be the only price in the text.
DIRECTION = "rises"
CATALYST = "the Fed cuts rates at its 19:00 UTC decision today"
INVALIDATION = LOW_24H  # breaking the 24h low proves the bounce call wrong

TEXT = (
    f"ETH {DIRECTION} tomorrow as {CATALYST}, "
    "extending the bounce off the weekend low. "
    f"Invalidated below ${INVALIDATION:,}."
)

HEDGE_WORDS = ("maybe", "could", "might", "possibly", "around", "roughly",
               "between", "range", "~", "or lower", "or higher", "either")


def verify_invalidation_single_price(text: str) -> None:
    """Stricter check: the invalidation price must be the ONLY price in the
    text, appearing exactly once, so the judge cannot read a second level
    (a target, a reference low) as another invalidation."""
    prices = re.findall(r"\$[\d,]+", text)
    assert prices == [f"${INVALIDATION:,}"] , (
        f"expected exactly one price ${INVALIDATION:,}, found {prices}")
    assert text.count(f"${INVALIDATION:,}") == 1, "invalidation price repeated"


def verify(text: str) -> None:
    """Self-check: the level in the text must equal the level from the data."""
    assert 1 <= len(text) <= 240, f"length {len(text)} outside 1-240"
    assert text.count(".") >= 2, "expected two sentences"
    assert DIRECTION in text, "direction missing"
    assert CATALYST in text, "catalyst missing"
    # Invalidation is the 24h low, below the current price (long call).
    assert INVALIDATION == LOW_24H, "invalidation must equal the 24h low"
    assert INVALIDATION < PRICE_NOW, "long-call invalidation must sit below spot"
    assert INVALIDATION < HIGH_DEC8, "invalidation must sit below the Dec 8 high"
    assert f"${INVALIDATION:,}" in text, "invalidation price missing from text"
    verify_invalidation_single_price(text)
    lowered = text.lower()
    for word in HEDGE_WORDS:
        assert word not in lowered, f"hedged/vague wording: {word!r}"
    assert "falls" not in lowered and "drops" not in lowered, "two-sided call"


def main() -> None:
    verify(TEXT)
    out_path = "/output/entry.txt"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(TEXT)
    print(f"wrote {len(TEXT)} chars to {out_path}")
    print(TEXT)


if __name__ == "__main__":
    main()
