from pathlib import Path
import pandas as pd
import requests

RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

SCHEMES = {
    "125497": "hdfc_top_100_direct",
    "119551": "sbi_bluechip",
    "120503": "icici_bluechip",
    "118632": "nippon_large_cap",
    "119092": "axis_bluechip",
    "120841": "kotak_bluechip",
}

FIVE_KEY_CODES = ["119551", "120503", "118632", "119092", "120841"]


def fetch_scheme_nav(scheme_code: str, timeout: int = 20) -> tuple[dict, pd.DataFrame]:
    """Fetch scheme metadata and NAV time series from mfapi.in."""
    url = f"https://api.mfapi.in/mf/{scheme_code}"
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    meta = payload.get("meta", {})
    records = payload.get("data", [])
    df = pd.DataFrame(records)

    if not df.empty:
        df["scheme_code"] = str(scheme_code)
        df["scheme_name"] = meta.get("scheme_name", SCHEMES.get(str(scheme_code), ""))
        df["fund_house"] = meta.get("fund_house", "")
        df["scheme_type"] = meta.get("scheme_type", "")
        df["scheme_category"] = meta.get("scheme_category", "")
        df["date_parsed"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
        df["nav_numeric"] = pd.to_numeric(df["nav"], errors="coerce")

    return meta, df


def main() -> None:
    
    _, hdfc_df = fetch_scheme_nav("125497")
    hdfc_path = RAW_DIR / "mfapi_125497_hdfc_top_100_direct.csv"
    hdfc_df.to_csv(hdfc_path, index=False)
    print(f"Saved HDFC Top 100 Direct (125497) -> {hdfc_path} ({hdfc_df.shape})")

    five_frames = []
    for code in FIVE_KEY_CODES:
        try:
            meta, df = fetch_scheme_nav(code)
            scheme_path = RAW_DIR / f"mfapi_{code}_{SCHEMES[code]}.csv"
            df.to_csv(scheme_path, index=False)
            five_frames.append(df)
            print(
                f"Fetched {code} ({meta.get('scheme_name', SCHEMES[code])}) -> "
                f"{len(df)} rows | latest NAV: {df['nav'].iloc[0] if not df.empty else 'N/A'}"
            )
        except Exception as exc:
            print(f"Error fetching scheme {code}: {exc}")

    if five_frames:
        combined_five = pd.concat(five_frames, ignore_index=True)
        combined_path = RAW_DIR / "mfapi_5_key_schemes_nav.csv"
        combined_five.to_csv(combined_path, index=False)
        print(f"Saved combined 5 key schemes -> {combined_path} ({combined_five.shape})")


if __name__ == "__main__":
    main()