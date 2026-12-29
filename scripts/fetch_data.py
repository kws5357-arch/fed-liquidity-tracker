import json
import os
import urllib.request
import urllib.parse
from datetime import datetime, timezone

API_KEY = os.environ["FRED_API_KEY"]

# 나중에 단기국채 지표를 추가할 때는 이 딕셔너리에 항목만 한 줄 추가하면 됩니다.
SERIES = {
    "walcl": "WALCL",          # 연준 총자산 (주간)
    "wtregen": "WTREGEN",      # 재무부 일반계정 TGA (주간)
    "rrpontsyd": "RRPONTSYD",  # 역레포 RRP (일간)
    "dtb3": "DTB3",            # 3개월 단기국채 수익률 (일간)
}


def fetch_series(series_id: str):
    params = urllib.parse.urlencode({
        "series_id": series_id,
        "api_key": API_KEY,
        "file_type": "json",
        "observation_start": "2020-01-01",
    })
    url = f"https://api.stlouisfed.org/fred/series/observations?{params}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    rows = []
    for item in payload.get("observations", []):
        val = item.get("value")
        if val in (None, "", "."):
            continue
        rows.append({"date": item["date"], "value": float(val)})
    rows.sort(key=lambda x: x["date"])
    return rows


def main():
    os.makedirs("data", exist_ok=True)
    result = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "series": {},
    }
    for key, sid in SERIES.items():
        result["series"][key] = fetch_series(sid)

    with open("data/dashboard.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
