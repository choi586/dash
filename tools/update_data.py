#!/usr/bin/env python3
"""김포·수원 영통동 날씨와 대기질을 받아 data.json과 index.html 내장 기본 데이터를 갱신한다.

사용법:
    python3 tools/update_data.py            # data.json + index.html 동시 갱신
    python3 tools/update_data.py --no-html  # data.json만 갱신
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import re
import subprocess
import sys
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data.json"
INDEX_PATH = ROOT / "index.html"
KST = ZoneInfo("Asia/Seoul")

CITIES = [
    ("gimpo", "김포", "Gimpo-si, Gyeonggi-do, South Korea"),
    ("suwon", "수원 영통동", "Yeongtong-dong, Suwon, Gyeonggi-do, South Korea"),
]

WEEKDAY_KO = {"Mon": "월", "Tue": "화", "Wed": "수", "Thu": "목", "Fri": "금", "Sat": "토", "Sun": "일"}

ATTRIBUTION_WEATHER = (
    '<a href="https://developer.apple.com/weatherkit/data-source-attribution/">'
    "&#xF8FF; Weather</a>"
)
ATTRIBUTION_AIR = '<a href="https://www.airkorea.or.kr/">AirKorea · 한국환경공단</a>'


def fetch(place: str) -> dict:
    proc = subprocess.run(["weather", place], capture_output=True, text=True)
    if proc.returncode != 0:
        raise SystemExit(f"weather 명령 실패({place}): {proc.stderr.strip() or proc.stdout.strip()}")
    result = json.loads(proc.stdout)
    if not result.get("ok"):
        raise SystemExit(f"weather 응답 오류({place}): {result}")
    return result["data"]


def slim_hour(hour: dict) -> dict:
    return {
        "time": hour["time"],
        "temp": hour["temperature_c"],
        "condition": hour["condition"],
        "pop": hour.get("precipitation_chance", 0),
    }


def slim_day(day: dict) -> dict:
    return {
        "date": day["date"],
        "weekday": WEEKDAY_KO.get(day.get("weekday", ""), ""),
        "condition": day["condition"],
        "high": day["high_c"],
        "low": day["low_c"],
        "pop": day.get("precipitation_chance", 0),
        "sunrise": day.get("sunrise", ""),
        "sunset": day.get("sunset", ""),
    }


def slim_city(key: str, name: str, data: dict) -> dict:
    now = data["now"]
    days = data["days"]
    today = days[0]
    hours = [slim_hour(h) for h in data["hours"]][:18]

    air = data.get("air_quality") or {}
    pm10 = air.get("pm10") or {}
    pm25 = air.get("pm25") or {}
    station = (air.get("station") or {}).get("name")

    return {
        "key": key,
        "name": name,
        "place": data["place"],
        "now": {
            "time": now["time"],
            "temp": now["temperature_c"],
            "feels": now["feels_like_c"],
            "condition": now["condition"],
            "humidity": now.get("humidity"),
            "wind_kmh": now.get("wind_kmh"),
            "wind_direction": now.get("wind_direction"),
            "uv": now.get("uv_index"),
            "night": is_night(now["time"]),
        },
        "today": {
            "high": today["high_c"],
            "low": today["low_c"],
            "pop": today.get("precipitation_chance", 0),
            "sunrise": today.get("sunrise", ""),
            "sunset": today.get("sunset", ""),
            "condition": today["condition"],
        },
        "hours": hours,
        "days": [slim_day(d) for d in days][:7],
        "air": {
            "available": bool(pm10 or pm25),
            "station": station,
            "observed_at": air.get("observed_at", ""),
            "pm10": {
                "value": pm10.get("value"),
                "grade_1h": pm10.get("grade_1h"),
                "grade_24h": pm10.get("grade_24h"),
            },
            "pm25": {
                "value": pm25.get("value"),
                "grade_1h": pm25.get("grade_1h"),
                "grade_24h": pm25.get("grade_24h"),
            },
        },
    }


def is_night(iso_time: str) -> bool:
    try:
        hour = dt.datetime.fromisoformat(iso_time).hour
    except ValueError:
        return False
    return hour >= 18 or hour < 6


def slots_from(data_prev: dict | None) -> dict:
    """배송·관심사 슬롯은 날씨 갱신과 따로 관리되므로 이전 값을 이어받는다."""
    if not data_prev:
        return {"delivery": [], "interests": []}
    slots = data_prev.get("slots") or {}
    return {
        "delivery": slots.get("delivery", []),
        "interests": slots.get("interests", []),
    }


def deliveries_from(data_prev: dict | None):
    """배송 현황은 별도로 갱신되므로 기존 값을 그대로 둔다."""
    return (data_prev or {}).get("deliveries") or {
        "source": "쿠팡",
        "updated_at": "",
        "updated_label": "",
        "in_transit": [],
        "recent": [],
    }


def dorm_meals_from(data_prev: dict | None):
    """기숙사 식단은 주간 단위로 따로 갱신되므로 기존 값을 그대로 둔다."""
    return (data_prev or {}).get("dorm_meals") or {}


def build() -> dict:
    try:
        prev = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        prev = None

    now = dt.datetime.now(KST).replace(microsecond=0)
    cities = {}
    for key, name, place in CITIES:
        cities[key] = slim_city(key, name, fetch(place))

    return {
        "generated_at": now.isoformat(),
        "generated_label": now.strftime("%m/%d %H:%M"),
        "generated_long": f"{now.year}년 {now.month}월 {now.day}일 "
        f"{WEEKDAY_KO.get(now.strftime('%a'), '')}요일 {now.hour:02d}:{now.minute:02d}",
        "updated_by": "수수 (Pickle)",
        "attribution": {"weather": ATTRIBUTION_WEATHER, "air": ATTRIBUTION_AIR},
        "cities": cities,
        "slots": slots_from(prev),
        "deliveries": deliveries_from(prev),
        "dorm_meals": dorm_meals_from(prev),
    }


def write_data(data: dict) -> None:
    DATA_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"data.json 갱신: {data['generated_label']}")


def write_inline(data: dict) -> None:
    """index.html 안의 기본 데이터 블록도 같이 갱신해 첫 로드·오프라인에서 최신값을 쓴다."""
    if not INDEX_PATH.exists():
        return
    html = INDEX_PATH.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    block = f"/*BUNDLED_DATA_START*/\nconst BUNDLED_DATA = {payload};\n/*BUNDLED_DATA_END*/"
    pattern = re.compile(r"/\*BUNDLED_DATA_START\*/.*?/\*BUNDLED_DATA_END\*/", re.S)
    if not pattern.search(html):
        print("index.html에 BUNDLED_DATA 블록이 없어 건너뜀", file=sys.stderr)
        return
    INDEX_PATH.write_text(pattern.sub(lambda _: block, html, count=1), encoding="utf-8")
    print("index.html 내장 데이터 갱신")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-html", action="store_true", help="index.html은 건드리지 않는다")
    args = parser.parse_args()

    data = build()
    write_data(data)
    if not args.no_html:
        write_inline(data)


if __name__ == "__main__":
    main()
