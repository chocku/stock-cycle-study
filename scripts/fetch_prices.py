"""Download weekly prices from Yahoo Finance and write data.js for the app. Personal use only."""
import json, sys, time, pathlib
import yfinance as yf

root = pathlib.Path(__file__).resolve().parent.parent
symbols = json.loads((root / "scripts" / "symbols.json").read_text())


def fetch(sym):
    for attempt in range(4):
        try:
            df = yf.Ticker(sym).history(start="2001-06-01", interval="1wk", auto_adjust=False)
            df = df.dropna(subset=["Open", "High", "Low", "Close"])
            if len(df) >= 30:
                return {
                    "t": [int(x.timestamp()) for x in df.index],
                    **{k: [round(float(v), 4) for v in df[n]] for k, n in (("o", "Open"), ("h", "High"), ("l", "Low"), ("c", "Close"))},
                    "v": [int(v) if v == v else 0 for v in df["Volume"]],
                }
            print(f"{sym}: only {len(df)} weeks")
        except Exception as exc:
            print(f"{sym}: {exc}")
        time.sleep(5 * (attempt + 1))
    return None


data, missing = {}, []
for sym in symbols:
    bars = fetch(sym)
    if bars:
        data[sym] = bars
    else:
        missing.append(sym)
    time.sleep(1)

print(f"got {len(data)} of {len(symbols)}; missing: {', '.join(missing) or 'none'}")
# Keep the old file if the download mostly failed
if "SPY" not in data or len(data) < len(symbols) * 0.8:
    sys.exit("Too many symbols failed; data.js left unchanged.")
(root / "data.js").write_text("window.PX=" + json.dumps(data, separators=(",", ":")) + ";\n")
(root / "prices-report.txt").write_text(f"{len(data)} of {len(symbols)} symbols\nmissing: {', '.join(missing) or 'none'}\n")
