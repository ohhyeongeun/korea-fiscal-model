#!/usr/bin/env python3
"""
한국은행 ECOS Open API 기반 금리-성장률(r-g) 동학 및 재정 지속가능성 분석 스크립트

사용법:
    1) 한국은행 ECOS Open API (https://ecos.bok.or.kr/api/)에서 무료 인증키 발급
    2) 환경 변수 설정:
       export ECOS_API_KEY="YOUR_API_KEY"
    3) 실행:
       python3 ecos_fiscal_research.py --start 2015 --end 2026 --out-dir ./ecos_out
       (API 키 없이 구조 검증만 하려면: python3 ecos_fiscal_research.py --show-spec)

주의:
    - 이 스크립트는 API 키를 코드에 저장하지 않으며 ECOS_API_KEY 환경 변수만 읽습니다.
    - 한국 국가채무(D1)·관리재정수지는 한국은행 ECOS가 원작성기관이 아니므로
      기획예산처/기재부(e-나라지표) 또는 국회예산정책처 NABOSTATS Open API에서 별도 조회해야 합니다.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ECOS_BASE_URL = "https://ecos.bok.or.kr/api/StatisticSearch"
USER_AGENT = "ecos-fiscal-research/1.0 (https://ecos.bok.or.kr/api/)"


@dataclass(frozen=True)
class SeriesSpec:
    alias: str
    stat_code: str
    cycle: str  # D: 일, M: 월, Q: 분기, A: 년
    item_code1: str
    item_code2: str = ""
    item_code3: str = ""
    item_code4: str = ""
    description: str = ""
    unit_hint: str = ""


# 검증된 한국은행 ECOS Open API 통계표·항목 코드
SERIES_SPECS: dict[str, SeriesSpec] = {
    "base_rate_daily": SeriesSpec(
        alias="base_rate_daily",
        stat_code="722Y001",
        cycle="D",
        item_code1="0101000",
        description="한국은행 기준금리 (일별)",
        unit_hint="%",
    ),
    "ktb_3y_monthly": SeriesSpec(
        alias="ktb_3y_monthly",
        stat_code="721Y001",
        cycle="M",
        item_code1="5020000",
        description="국고채(3년) 수익률 (월평균)",
        unit_hint="%",
    ),
    "ktb_10y_monthly": SeriesSpec(
        alias="ktb_10y_monthly",
        stat_code="721Y001",
        cycle="M",
        item_code1="5050000",
        description="국고채(10년) 수익률 (월평균)",
        unit_hint="%",
    ),
    "ktb_3y_daily": SeriesSpec(
        alias="ktb_3y_daily",
        stat_code="817Y002",
        cycle="D",
        item_code1="010200000",
        description="국고채(3년) 수익률 (일별)",
        unit_hint="%",
    ),
    "ktb_10y_daily": SeriesSpec(
        alias="ktb_10y_daily",
        stat_code="817Y002",
        cycle="D",
        item_code1="010210000",
        description="국고채(10년) 수익률 (일별)",
        unit_hint="%",
    ),
    "cpi_monthly": SeriesSpec(
        alias="cpi_monthly",
        stat_code="901Y009",
        cycle="M",
        item_code1="0",
        description="소비자물가지수 총지수 (2020=100, 월별)",
        unit_hint="2020=100",
    ),
    # 국민계정(200Y101/200Y111)은 기준년 개편 시 세부 ITEM_CODE1이 변동될 수 있으므로
    # StatisticItemList로 먼저 확인한 뒤 전체 테이블을 조회하도록 빈 item_code1 지원
    "national_accounts_annual": SeriesSpec(
        alias="national_accounts_annual",
        stat_code="200Y101",
        cycle="A",
        item_code1="",
        description="국민계정 주요지표 (연간지표: 명목/실질 GDP 성장률 등)",
        unit_hint="%, 조원 등",
    ),
    "gdp_deflator_annual": SeriesSpec(
        alias="gdp_deflator_annual",
        stat_code="200Y111",
        cycle="A",
        item_code1="",
        description="경제활동별 국내총생산 디플레이터 (연간)",
        unit_hint="2020=100",
    ),
}


def format_period(cycle: str, year: int, is_end: bool = False) -> str:
    if cycle == "A":
        return f"{year}"
    if cycle == "Q":
        return f"{year}Q4" if is_end else f"{year}Q1"
    if cycle == "M":
        return f"{year}12" if is_end else f"{year}01"
    if cycle == "D":
        return f"{year}1231" if is_end else f"{year}0101"
    raise ValueError(f"Unsupported cycle: {cycle}")


def build_statistic_search_url(
    api_key: str,
    spec: SeriesSpec,
    start_year: int,
    end_year: int,
    row_start: int = 1,
    row_end: int = 10000,
    fmt: str = "json",
    lang: str = "kr",
) -> str:
    start_dt = format_period(spec.cycle, start_year, is_end=False)
    end_dt = format_period(spec.cycle, end_year, is_end=True)
    parts = [
        ECOS_BASE_URL,
        urllib.parse.quote(api_key, safe=""),
        fmt,
        lang,
        str(row_start),
        str(row_end),
        spec.stat_code,
        spec.cycle,
        start_dt,
        end_dt,
    ]
    if spec.item_code1:
        parts.append(spec.item_code1)
        for extra in (spec.item_code2, spec.item_code3, spec.item_code4):
            if extra:
                parts.append(extra)
    return "/".join(parts)


def fetch_ecos_rows(
    api_key: str,
    spec: SeriesSpec,
    start_year: int,
    end_year: int,
    page_size: int = 5000,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    row_start = 1

    while True:
        row_end = row_start + page_size - 1
        url = build_statistic_search_url(
            api_key=api_key,
            spec=spec,
            start_year=start_year,
            end_year=end_year,
            row_start=row_start,
            row_end=row_end,
        )
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raise RuntimeError(f"ECOS HTTP 오류 ({spec.alias}): {exc.code} {exc.reason}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"ECOS 네트워크 오류 ({spec.alias}): {exc.reason}") from exc

        if "RESULT" in payload:
            code = payload["RESULT"].get("CODE", "")
            msg = payload["RESULT"].get("MESSAGE", "")
            if code == "INFO-200":  # 해당 데이터 없음
                break
            raise RuntimeError(f"ECOS API 오류 ({spec.alias}): [{code}] {msg}")

        block = payload.get("StatisticSearch", {})
        batch = block.get("row", [])
        total = int(block.get("list_total_count", 0))
        rows.extend(batch)

        if not batch or row_end >= total:
            break
        row_start = row_end + 1

    return rows


def to_float(value: Any) -> float | None:
    if value is None:
        return None
    text = str(value).replace(",", "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def annual_average_from_rows(rows: list[dict[str, Any]]) -> dict[int, float]:
    buckets: dict[int, list[float]] = {}
    for row in rows:
        t = str(row.get("TIME", ""))
        if len(t) < 4 or not t[:4].isdigit():
            continue
        val = to_float(row.get("DATA_VALUE"))
        if val is None:
            continue
        buckets.setdefault(int(t[:4]), []).append(val)
    return {yr: sum(vals) / len(vals) for yr, vals in sorted(buckets.items()) if vals}


def compute_yoy_from_annual_index(annual_index: dict[int, float]) -> dict[int, float]:
    out: dict[int, float] = {}
    years = sorted(annual_index)
    for yr in years:
        if (yr - 1) in annual_index and annual_index[yr - 1] != 0:
            out[yr] = (annual_index[yr] / annual_index[yr - 1] - 1.0) * 100.0
    return out


def extract_nominal_gdp_growth(rows: list[dict[str, Any]]) -> dict[int, float]:
    """
    200Y101 전체 응답에서 '국내총생산'과 '명목' 및 '증감률/성장률' 키워드로
    연간 명목 GDP 성장률(%)을 추출합니다.
    """
    result: dict[int, float] = {}
    for row in rows:
        item_name = str(row.get("ITEM_NAME1", ""))
        unit_name = str(row.get("UNIT_NAME", ""))
        if ("명목" in item_name) and ("국내총생산" in item_name or "GDP" in item_name) and ("%" in unit_name):
            t = str(row.get("TIME", ""))
            val = to_float(row.get("DATA_VALUE"))
            if len(t) >= 4 and t[:4].isdigit() and val is not None:
                result[int(t[:4])] = val
    return dict(sorted(result.items()))


def extract_gdp_deflator_yoy(rows: list[dict[str, Any]]) -> dict[int, float]:
    """
    200Y111 응답에서 총계('국내총생산') 지수를 찾아 전년 대비 상승률(%)로 환산합니다.
    """
    idx_map: dict[int, float] = {}
    for row in rows:
        item_name = str(row.get("ITEM_NAME1", "")).strip()
        if item_name in {"국내총생산(시장가격)", "국내총생산", "총부가가치"}:
            t = str(row.get("TIME", ""))
            val = to_float(row.get("DATA_VALUE"))
            if len(t) == 4 and t.isdigit() and val is not None:
                idx_map[int(t)] = val
    return compute_yoy_from_annual_index(idx_map)


def debt_stabilizing_primary_balance(r_pct: float, g_pct: float, b_target_pct: float) -> float:
    """
    pb* = ((r - g) / (1 + g)) * b*
    r_pct, g_pct, b_target_pct는 모두 백분율(%) 단위. 반환값은 GDP 대비 % 단위.
    """
    r = r_pct / 100.0
    g = g_pct / 100.0
    return ((r - g) / (1.0 + g)) * b_target_pct


def save_raw_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def print_spec_table() -> None:
    print("검증된 한국은행 ECOS Open API StatisticSearch 사양")
    print("=" * 78)
    print(
        f"엔드포인트: {ECOS_BASE_URL}/{{API_KEY}}/json/kr/{{START}}/{{END}}/{{STAT_CODE}}/{{CYCLE}}/{{START_DT}}/{{END_DT}}/{{ITEM_CODE1}}"
    )
    print("-" * 78)
    for spec in SERIES_SPECS.values():
        item = spec.item_code1 if spec.item_code1 else "(StatisticItemList 확인 또는 전체조회)"
        print(f"- {spec.alias:<26} | {spec.stat_code} | 주기:{spec.cycle} | 항목:{item} | {spec.description}")
    print("-" * 78)
    print(
        "※ 참고: 한국 국가채무(D1)·관리재정수지는 기획예산처/기재부(e-나라지표) 및 국회예산정책처 NABOSTATS Open API 대상입니다."
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="한국은행 ECOS API 기반 r-g 및 기초재정수지(pb*) 분석")
    parser.add_argument("--start", type=int, default=2015, help="조회 시작 연도 (기본: 2015)")
    parser.add_argument("--end", type=int, default=2026, help="조회 종료 연도 (기본: 2026)")
    parser.add_argument("--out-dir", type=Path, default=Path("./ecos_out"), help="CSV 저장 폴더")
    parser.add_argument(
        "--debt-targets",
        type=float,
        nargs="+",
        default=[48.0, 55.0, 60.0],
        help="pb* 계산용 목표 GDP 대비 채무비율 b* (%%) 목록",
    )
    parser.add_argument("--show-spec", action="store_true", help="API 호출 없이 검증된 ECOS 코드표만 출력")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if args.show_spec:
        print_spec_table()
        return 0

    api_key = os.environ.get("ECOS_API_KEY", "").strip()
    if not api_key:
        print(
            "오류: ECOS_API_KEY 환경 변수가 설정되지 않았습니다.\n"
            '  export ECOS_API_KEY="발급받은_인증키"\n'
            "  python3 ecos_fiscal_research.py --start 2015 --end 2026\n"
            "코드표만 확인하려면 --show-spec 옵션을 사용하세요.",
            file=sys.stderr,
        )
        return 1

    args.out_dir.mkdir(parents=True, exist_ok=True)
    raw_store: dict[str, list[dict[str, Any]]] = {}

    for alias in (
        "ktb_3y_monthly",
        "ktb_10y_monthly",
        "cpi_monthly",
        "national_accounts_annual",
        "gdp_deflator_annual",
    ):
        spec = SERIES_SPECS[alias]
        print(f"[조회 중] {spec.description} ({spec.stat_code}/{spec.cycle})...")
        rows = fetch_ecos_rows(api_key, spec, args.start, args.end)
        raw_store[alias] = rows
        save_raw_csv(args.out_dir / f"{alias}.csv", rows)
        print(f"  -> {len(rows)}행 저장됨 ({args.out_dir / f'{alias}.csv'})")

    ktb3_ann = annual_average_from_rows(raw_store["ktb_3y_monthly"])
    ktb10_ann = annual_average_from_rows(raw_store["ktb_10y_monthly"])
    cpi_idx_ann = annual_average_from_rows(raw_store["cpi_monthly"])
    cpi_yoy = compute_yoy_from_annual_index(cpi_idx_ann)
    nom_g_ann = extract_nominal_gdp_growth(raw_store["national_accounts_annual"])
    defl_yoy = extract_gdp_deflator_yoy(raw_store["gdp_deflator_annual"])

    years = sorted(set(ktb3_ann) | set(ktb10_ann) | set(nom_g_ann) | set(cpi_yoy))
    summary_path = args.out_dir / "annual_r_minus_g_summary.csv"
    fieldnames = [
        "year",
        "ktb_3y_avg_pct",
        "ktb_10y_avg_pct",
        "cpi_yoy_pct",
        "gdp_deflator_yoy_pct",
        "nominal_gdp_g_pct",
        "spread_r10_minus_g_pp",
    ]
    for b in args.debt_targets:
        fieldnames.append(f"pb_star_b{int(b)}_pct")

    with summary_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for yr in years:
            r3 = ktb3_ann.get(yr)
            r10 = ktb10_ann.get(yr)
            cpi = cpi_yoy.get(yr)
            defl = defl_yoy.get(yr)
            g = nom_g_ann.get(yr)
            spread = (r10 - g) if (r10 is not None and g is not None) else None

            row_out: dict[str, Any] = {
                "year": yr,
                "ktb_3y_avg_pct": f"{r3:.2f}" if r3 is not None else "",
                "ktb_10y_avg_pct": f"{r10:.2f}" if r10 is not None else "",
                "cpi_yoy_pct": f"{cpi:.2f}" if cpi is not None else "",
                "gdp_deflator_yoy_pct": f"{defl:.2f}" if defl is not None else "",
                "nominal_gdp_g_pct": f"{g:.2f}" if g is not None else "",
                "spread_r10_minus_g_pp": f"{spread:+.2f}" if spread is not None else "",
            }
            for b in args.debt_targets:
                if r10 is not None and g is not None:
                    pb = debt_stabilizing_primary_balance(r10, g, b)
                    row_out[f"pb_star_b{int(b)}_pct"] = f"{pb:+.2f}"
                else:
                    row_out[f"pb_star_b{int(b)}_pct"] = ""
            writer.writerow(row_out)

    print(f"\n[완료] 연간 r-g 및 기초재정수지(pb*) 요약 저장: {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
