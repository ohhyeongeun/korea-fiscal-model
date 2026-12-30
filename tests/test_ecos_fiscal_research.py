from __future__ import annotations

import csv
import io
import json
import math
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import pytest

import ecos_fiscal_research as efr


class _FakeHTTPResponse:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> _FakeHTTPResponse:
        return self

    def __exit__(self, *args: object) -> None:
        return None


def test_format_period_all_cycles() -> None:
    assert efr.format_period("A", 2025, is_end=False) == "2025"
    assert efr.format_period("A", 2025, is_end=True) == "2025"
    assert efr.format_period("Q", 2025, is_end=False) == "2025Q1"
    assert efr.format_period("Q", 2025, is_end=True) == "2025Q4"
    assert efr.format_period("M", 2025, is_end=False) == "202501"
    assert efr.format_period("M", 2025, is_end=True) == "202512"
    assert efr.format_period("D", 2025, is_end=False) == "20250101"
    assert efr.format_period("D", 2025, is_end=True) == "20251231"

    with pytest.raises(ValueError, match="Unsupported cycle"):
        efr.format_period("W", 2025)


def test_build_statistic_search_url_encodes_key_and_items() -> None:
    spec = efr.SeriesSpec(
        alias="custom",
        stat_code="721Y001",
        cycle="M",
        item_code1="5050000",
        item_code2="EXTRA2",
    )
    url = efr.build_statistic_search_url(
        api_key="key/with space",
        spec=spec,
        start_year=2020,
        end_year=2025,
        row_start=1,
        row_end=500,
    )
    assert url == (
        "https://ecos.bok.or.kr/api/StatisticSearch/key%2Fwith%20space/"
        "json/kr/1/500/721Y001/M/202001/202512/5050000/EXTRA2"
    )

    open_spec = efr.SERIES_SPECS["national_accounts_annual"]
    open_url = efr.build_statistic_search_url("DEMO", open_spec, 2020, 2024)
    assert open_url.endswith("/200Y101/A/2020/2024")


def test_to_float_handles_commas_whitespace_and_invalid() -> None:
    assert efr.to_float("1,234.56") == pytest.approx(1234.56)
    assert efr.to_float("  -0.75 ") == pytest.approx(-0.75)
    assert efr.to_float(3.5) == pytest.approx(3.5)
    assert efr.to_float("") is None
    assert efr.to_float(None) is None
    assert efr.to_float("N/A") is None


def test_annual_average_and_yoy_calculations() -> None:
    rows = [
        {"TIME": "202301", "DATA_VALUE": "3.0"},
        {"TIME": "202302", "DATA_VALUE": "4.0"},
        {"TIME": "202401", "DATA_VALUE": "3.5"},
        {"TIME": "202402", "DATA_VALUE": "invalid"},
        {"TIME": "bad", "DATA_VALUE": "9.9"},
    ]
    avg = efr.annual_average_from_rows(rows)
    assert avg == {2023: pytest.approx(3.5), 2024: pytest.approx(3.5)}

    yoy = efr.compute_yoy_from_annual_index({2022: 100.0, 2023: 103.6, 2024: 106.19, 2026: 110.0})
    assert set(yoy.keys()) == {2023, 2024}
    assert yoy[2023] == pytest.approx(3.6)
    assert yoy[2024] == pytest.approx((106.19 / 103.6 - 1.0) * 100.0)


def test_extract_nominal_gdp_growth_and_deflator_yoy() -> None:
    na_rows = [
        {"ITEM_NAME1": "국내총생산(명목, 성장률)", "UNIT_NAME": "%", "TIME": "2023", "DATA_VALUE": "3.4"},
        {"ITEM_NAME1": "국내총생산(실질, 성장률)", "UNIT_NAME": "%", "TIME": "2023", "DATA_VALUE": "1.4"},
        {"ITEM_NAME1": "명목 GDP 성장률", "UNIT_NAME": "%", "TIME": "2024", "DATA_VALUE": "6.2"},
        {"ITEM_NAME1": "명목 국내총생산", "UNIT_NAME": "조원", "TIME": "2024", "DATA_VALUE": "2550"},
    ]
    assert efr.extract_nominal_gdp_growth(na_rows) == {2023: pytest.approx(3.4), 2024: pytest.approx(6.2)}

    defl_rows = [
        {"ITEM_NAME1": "국내총생산(시장가격)", "TIME": "2023", "DATA_VALUE": "108.0"},
        {"ITEM_NAME1": "국내총생산(시장가격)", "TIME": "2024", "DATA_VALUE": "112.32"},
        {"ITEM_NAME1": "농림어업", "TIME": "2024", "DATA_VALUE": "999.0"},
    ]
    defl_yoy = efr.extract_gdp_deflator_yoy(defl_rows)
    assert defl_yoy == {2024: pytest.approx(4.0)}


def test_debt_stabilizing_primary_balance_matches_lean_theorems() -> None:
    pb_pos = efr.debt_stabilizing_primary_balance(r_pct=4.0, g_pct=2.0, b_target_pct=50.0)
    assert pb_pos > 0
    assert math.isclose(pb_pos, ((0.04 - 0.02) / 1.02) * 50.0, rel_tol=1e-12)

    pb_neg = efr.debt_stabilizing_primary_balance(r_pct=2.5, g_pct=4.5, b_target_pct=50.0)
    assert pb_neg < 0

    pb_double = efr.debt_stabilizing_primary_balance(r_pct=4.0, g_pct=2.0, b_target_pct=100.0)
    assert pb_double == pytest.approx(2.0 * pb_pos)

    pb_higher_g = efr.debt_stabilizing_primary_balance(r_pct=4.0, g_pct=3.0, b_target_pct=50.0)
    assert pb_higher_g < pb_pos


def test_fetch_ecos_rows_pagination_and_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    spec = efr.SERIES_SPECS["ktb_10y_monthly"]
    calls: list[str] = []

    def fake_urlopen(req: urllib.request.Request, timeout: int = 30) -> _FakeHTTPResponse:
        calls.append(req.full_url)
        if "/1/2/" in req.full_url:
            return _FakeHTTPResponse(
                {
                    "StatisticSearch": {
                        "list_total_count": 3,
                        "row": [
                            {"TIME": "202401", "DATA_VALUE": "3.3"},
                            {"TIME": "202402", "DATA_VALUE": "3.4"},
                        ],
                    }
                }
            )
        return _FakeHTTPResponse(
            {
                "StatisticSearch": {
                    "list_total_count": 3,
                    "row": [{"TIME": "202403", "DATA_VALUE": "3.5"}],
                }
            }
        )

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    rows = efr.fetch_ecos_rows("DEMO", spec, 2024, 2024, page_size=2)
    assert len(rows) == 3
    assert len(calls) == 2

    monkeypatch.setattr(
        urllib.request,
        "urlopen",
        lambda req, timeout=30: _FakeHTTPResponse({"RESULT": {"CODE": "INFO-200", "MESSAGE": "해당 데이터 없음"}}),
    )
    assert efr.fetch_ecos_rows("DEMO", spec, 2024, 2024) == []

    monkeypatch.setattr(
        urllib.request,
        "urlopen",
        lambda req, timeout=30: _FakeHTTPResponse({"RESULT": {"CODE": "ERROR-100", "MESSAGE": "필수 값 누락"}}),
    )
    with pytest.raises(RuntimeError, match="ERROR-100"):
        efr.fetch_ecos_rows("DEMO", spec, 2024, 2024)

    def raise_http_error(req: urllib.request.Request, timeout: int = 30) -> _FakeHTTPResponse:
        raise urllib.error.HTTPError(req.full_url, 503, "Service Unavailable", {}, io.BytesIO(b""))

    monkeypatch.setattr(urllib.request, "urlopen", raise_http_error)
    with pytest.raises(RuntimeError, match="503"):
        efr.fetch_ecos_rows("DEMO", spec, 2024, 2024)


def test_main_show_spec_and_missing_key(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr("sys.argv", ["ecos_fiscal_research.py", "--show-spec"])
    assert efr.main() == 0
    out = capsys.readouterr().out
    assert "721Y001" in out
    assert "200Y101" in out

    monkeypatch.delenv("ECOS_API_KEY", raising=False)
    monkeypatch.setattr("sys.argv", ["ecos_fiscal_research.py"])
    assert efr.main() == 1
    assert "ECOS_API_KEY" in capsys.readouterr().err


def test_main_end_to_end_generates_summary_csv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sample_data: dict[str, list[dict[str, Any]]] = {
        "ktb_3y_monthly": [{"TIME": "202401", "DATA_VALUE": "3.10"}, {"TIME": "202402", "DATA_VALUE": "3.30"}],
        "ktb_10y_monthly": [{"TIME": "202401", "DATA_VALUE": "3.40"}, {"TIME": "202402", "DATA_VALUE": "3.60"}],
        "cpi_monthly": [
            {"TIME": "202301", "DATA_VALUE": "110.0"},
            {"TIME": "202401", "DATA_VALUE": "112.75"},
        ],
        "national_accounts_annual": [
            {"ITEM_NAME1": "국내총생산(명목, 성장률)", "UNIT_NAME": "%", "TIME": "2024", "DATA_VALUE": "5.0"}
        ],
        "gdp_deflator_annual": [
            {"ITEM_NAME1": "국내총생산(시장가격)", "TIME": "2023", "DATA_VALUE": "100.0"},
            {"ITEM_NAME1": "국내총생산(시장가격)", "TIME": "2024", "DATA_VALUE": "103.0"},
        ],
    }

    monkeypatch.setenv("ECOS_API_KEY", "TEST_KEY")
    monkeypatch.setattr(efr, "fetch_ecos_rows", lambda api_key, spec, s, e: sample_data[spec.alias])
    monkeypatch.setattr(
        "sys.argv",
        [
            "ecos_fiscal_research.py",
            "--start",
            "2023",
            "--end",
            "2024",
            "--out-dir",
            str(tmp_path),
            "--debt-targets",
            "50",
        ],
    )

    assert efr.main() == 0
    summary_path = tmp_path / "annual_r_minus_g_summary.csv"
    assert summary_path.exists()

    with summary_path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    row_2024 = next(r for r in rows if r["year"] == "2024")
    assert row_2024["ktb_3y_avg_pct"] == "3.20"
    assert row_2024["ktb_10y_avg_pct"] == "3.50"
    assert row_2024["cpi_yoy_pct"] == "2.50"
    assert row_2024["gdp_deflator_yoy_pct"] == "3.00"
    assert row_2024["nominal_gdp_g_pct"] == "5.00"
    assert row_2024["spread_r10_minus_g_pp"] == "-1.50"
    assert row_2024["pb_star_b50_pct"] == "-0.71"
