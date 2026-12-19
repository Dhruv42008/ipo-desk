import json
import urllib.request
from datetime import datetime, timezone, timedelta

def fetch_nse_ipos():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json",
        "Referer": "https://www.nseindia.com/market-data/all-upcoming-issues-ipo"
    }
    url = "https://www.nseindia.com/api/ipo-current-issue"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data if isinstance(data, list) else []
    except Exception as e:
        print("NSE fetch error:", e)
        return []

def build_ipo_list():
    raw_ipos = fetch_nse_ipos()
    ipos = []

    for item in raw_ipos:
        name = item.get("companyName") or item.get("symbol") or ""
        if not name:
            continue

        start = item.get("issueStartDate") or ""
        end = item.get("issueEndDate") or ""
        price = item.get("issuePrice") or "-"
        lot = str(item.get("minBidQuantity") or item.get("lotSize") or item.get("lot") or item.get("bidLot") or "-")
        sub_raw = item.get("noOfTime") or item.get("subscription") or ""
        try:
            sub = f"{float(sub_raw):.2f}x" if sub_raw not in ("", None) else "-"
        except ValueError:
            sub = f"{sub_raw}x" if sub_raw and not str(sub_raw).endswith("x") else (str(sub_raw) if sub_raw else "-")
        ipos.append({
            "name": name,
            "status": "Open",
            "openDate": start,
            "closeDate": end,
            "priceBand": str(price),
            "lotSize": lot,
            "sub": sub,
            "qibSub": "-",
            "niiSub": "-",
            "retailSub": "-",
            "rating": "-",
            "peRatio": "-",
            "anchorInfo": "-",
            "registrarUrl": "https://kosmic.kfintech.com/ipostatus/"
        })

    ist = timezone(timedelta(hours=5, minutes=30))
    return {
        "updatedAt": datetime.now(ist).strftime("%d-%b %H:%M IST"),
        "ipos": ipos
    }

if __name__ == "__main__":
    result = build_ipo_list()
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(result['ipos'])} IPOs to data.json")
