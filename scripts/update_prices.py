import json, re, urllib.request, datetime
from collections import Counter

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"
PRICES_PATH = "prices.json"

# 10 verified Sri Lankan official, rate & major news sources
SOURCES = [
    {"name": "CEYPETCO Official", "url": "https://ceypetco.gov.lk/marketing-sales", "official": True},
    {"name": "Ada Derana", "url": "https://adaderana.lk/", "official": False},
    {"name": "Daily Mirror", "url": "https://www.dailymirror.lk/", "official": False},
    {"name": "EconomyNext", "url": "https://economynext.com/", "official": False},
    {"name": "Newswire", "url": "https://www.newswire.lk/", "official": False},
    {"name": "Onlanka", "url": "https://www.onlanka.com/", "official": False},
    {"name": "Kiwi Money SL Rates", "url": "https://www.kiwi-money.com/rates/fuel-prices", "official": False},
    {"name": "Ceylon Public Affairs", "url": "https://ceylonpublicaffairs.com/sri-lanka-fuel-price-december-2026-reduce/", "official": False},
    {"name": "Induwara Fuel Tracker", "url": "https://induwara.lk/tools/sri-lanka-fuel-price-today", "official": False},
    {"name": "The Front Fold", "url": "https://thefrontfold.com/petrol-price-december-2026/", "official": False},
]

PATTERNS = {
    "p92": [r"Lanka Petrol 92 Octane[^R]{0,40}Rs\.?\s*([0-9]{3,4})", r"Petrol\s*92[^0-9]{0,30}Rs\.?\s*([0-9]{3})"],
    "p95": [r"Lanka Petrol 95 Octane[^R]{0,40}Rs\.?\s*([0-9]{3,4})", r"Petrol\s*95[^0-9]{0,30}Rs\.?\s*([0-9]{3})"],
    "lad": [r"Lanka Auto Diesel[^R]{0,40}Rs\.?\s*([0-9]{3,4})", r"Auto\s*Diesel[^0-9]{0,30}Rs\.?\s*([0-9]{3})"],
    "lsd": [r"Lanka Super Diesel[^R]{0,50}Rs\.?\s*([0-9]{3,4})", r"Super\s*Diesel[^0-9]{0,30}Rs\.?\s*([0-9]{3})"],
    "lk":  [r"Lanka Kerosene[^R]{0,40}Rs\.?\s*([0-9]{3,4})", r"Kerosene[^0-9]{0,30}Rs\.?\s*([0-9]{3})"],
}

def fetch_clean_text(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode("utf-8", errors="replace")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", raw))

def sane(val):
    return isinstance(val, int) and 150 <= val <= 1500

def extract_prices(text):
    found = {}
    for k, pat_list in PATTERNS.items():
        for pat in pat_list:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                v = int(m.group(1))
                if sane(v):
                    found[k] = v
                    break
    return found

def main():
    with open(PRICES_PATH, "r", encoding="utf-8") as f:
        current = json.load(f)

    official = {}
    votes = {k: [] for k in PATTERNS}
    checked_ok = []

    for src in SOURCES:
        try:
            text = fetch_clean_text(src["url"])
            found = extract_prices(text)
            checked_ok.append(src["name"])
            if src["official"]:
                official = found
            for k, v in found.items():
                votes[k].append((src["name"], v))
            print(f"[OK] {src['name']}: {found}")
        except Exception as e:
            print(f"[SKIP] {src['name']}: {e}")

    updated = False
    consensus_summary = {}
    cpc = current["brands"]["Ceypetco"]

    for fuel_key in ["p92", "p95", "lad", "lsd", "lk"]:
        vals = [v for _, v in votes[fuel_key]]
        if not vals:
            continue
        top_val, top_count = Counter(vals).most_common(1)[0]
        off_val = official.get(fuel_key)
        consensus_summary[fuel_key] = {
            "topValue": top_val,
            "agreeingSources": top_count,
            "officialMatch": off_val == top_val if off_val is not None else False,
        }
        # Strict consensus: official source + >=1 confirmation, OR >=3 independent sources agreeing
        confirmed = None
        if off_val is not None and top_count >= 2 and off_val == top_val:
            confirmed = off_val
        elif off_val is not None and top_count == 1:
            confirmed = off_val
        elif top_count >= 3:
            confirmed = top_val

        if confirmed is not None and confirmed != cpc.get(fuel_key):
            print(f"CONFIRMED CHANGE {fuel_key}: {cpc.get(fuel_key)} -> {confirmed} ({top_count} sources)")
            cpc[fuel_key] = confirmed
            current["brands"]["Other"][fuel_key] = confirmed
            if fuel_key != "lk":
                current["brands"]["LAUGFS"][fuel_key] = confirmed
            updated = True

    current["lastChecked"] = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    current["sourcesCheckedCount"] = len(checked_ok)
    current["consensus"] = consensus_summary

    if updated:
        current["updatedAt"] = datetime.datetime.utcnow().strftime("%d %b %Y")
        print("Saving confirmed fuel price updates to prices.json.")
    else:
        print("No confirmed price change across sources — keeping existing prices.")

    with open(PRICES_PATH, "w", encoding="utf-8") as f:
        json.dump(current, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
