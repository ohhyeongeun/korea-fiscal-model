[한국어](ecos-rg-research.md) | [English](ecos-rg-research.en.md) | [README (English)](README.en.md)

# Research on Interest-Rate–Growth-Rate (r−g) Dynamics and Fiscal Sustainability Based on the Bank of Korea's ECOS

A summary of the official statistical-code specifications of the ECOS Open
API, macroeconomic indicators for 2020–2026, scenarios for the
debt-stabilizing primary balance (pb*), and implications for fiscal rules
and the National Pension (as of December 17, 2026).

South Korea's interest-rate–growth-rate spread (r−g) remained in negative
territory, at about −2.98%p in 2024 and about −1.51%p in 2025, but with
the shift to monetary tightening in the second half of 2026 (base rate
3.25%; October average 10-year Korea Treasury Bond yield 4.21%), it has
entered a phase in which the refinancing interest burden will grow. At
government debt ratios of 48–60%, if r−g turns to +1.0%p, a primary-balance
surplus of +0.47% to +0.58% of GDP is needed to stabilize debt; together
with the 2026 managed fiscal balance (−3.9%) and the long-term outlook for
pension-fund exhaustion, the structure is one in which the medium-term
burden of the fiscal rule (−3% / −2%) grows.

| Indicator | Value |
|---|---|
| Bank of Korea base rate (November 26, 2026) | 3.25% |
| 10-year Korea Treasury Bond (October 2026 average) | 4.21% |
| Government debt D1/GDP (2026 budget) | 51.6% |
| Managed fiscal balance/GDP (2026 budget) | −3.9% |

## ECOS Open API Specifications and Code Mapping

The time-series query endpoint of the Bank of Korea ECOS Open API has the
form `https://ecos.bok.or.kr/api/StatisticSearch/{API_KEY}/json/kr/{START}/{END}/{STAT_CODE}/{CYCLE}/{START_DT}/{END_DT}/{ITEM_CODE1}`.
Date formats are specified as YYYYMMDD, YYYYMM, and YYYY according to the
daily (D), monthly (M), and annual (A) cycles.

| Indicator category | STAT_CODE | ITEM_CODE1 / cycle | Notes and source category |
|---|---|---|---|
| Bank of Korea base rate | 722Y001 | 0101000 (D) | Annual %, based on Monetary Policy Board decisions |
| 3-year / 10-year Korea Treasury Bonds (monthly) | 721Y001 | 5020000 / 5050000 (M) | Proxy variable for r, period average (annual %) |
| 3-year / 10-year Korea Treasury Bonds (daily) | 817Y002 | 010200000 / 010210000 (D) | The 5-year bond is 010200001 |
| Consumer Price Index (CPI) | 901Y009 | 0 (M) | All items (2020=100), converted to year-on-year |
| Nominal and real GDP growth rates | 200Y101 | Full query of key indicators (A) | The quarterly table is 200Y102 (Q) |
| GDP deflator | 200Y111 | Check the total item (A/Q) | By expenditure is 200Y112 |

### Distinguishing the Original Compiling Agencies for Government Debt (D1) and the Fiscal Balance

ECOS is not the official original source of South Korea's government debt
(D1) statistics. D1 and the managed fiscal balance originate from the
Ministry of Planning and Budget / Ministry of Economy and Finance (the
Government Debt Management Report; e-Nara Indicators idx_cd=1106), and
when querying via an Open API, the National Assembly Budget Office's
NABOSTATS should be used (T191673005927817 for government debt relative to
GDP, T183213000709195 for the fiscal balance, and T201033006361599 for D2).

## Macroeconomic Indicators and the r−g Phase, 2020–2026

This is based on published Bank of Korea press releases, e-Nara Indicators,
and NABO outlooks. In 2024–2025, nominal growth exceeded the 10-year Korea
Treasury Bond yield, in an accommodative r−g (< 0) range, but in 2026 a
surge in nominal growth driven by a semiconductor-export boom and a shift
to monetary tightening (base rate 2.50%→3.25%; October average 10-year
Korea Treasury Bond yield 4.21%) are proceeding simultaneously.

| Year | Base rate / 3- and 10-year Korea Treasury Bonds | Real and nominal GDP growth | CPI / deflator |
|---|---|---|---|
| 2020 | 0.50% / 0.99·1.50% | −0.7% / +0.4% | 0.5% / — |
| 2021 | 1.00% / 1.39·2.07% | +4.6% / — | 2.5% / — |
| 2022 | 3.25% / 3.20·3.37% | +2.7% / — | 5.1% / +1.3% |
| 2023 | 3.50% / 3.57·3.64% | +1.6% / — | 3.6% / +2.1% |
| 2024 | 3.00% / 3.11·3.22% | +2.2% / +6.2% | 2.3% / +4.1% |
| 2025p | 2.50% / 2.57·2.89% | +1.1% / +4.4% | 2.1% / +3.1% |
| 2026f | 3.25%* / 3.86·4.21%** | +3.9%*** / +22.0%† | +2.7%† / — |

Note: The 2020–2025 base rates are year-end values, and the Korea Treasury
Bond yields are annual averages. *Based on the November 26, 2026 decision.
**October 2026 average. ***Bank of Korea November 2026 outlook.
†National Assembly Budget Office (NABO) 2026 annual outlook. Dashes (—) are
items not yet finalized or omitted within the scope of this public-data
query; they are filled in with raw time series when calling with an
ECOS_API_KEY.

### Trend in the 10-Year Korea Treasury Bond Yield (by period)

Annual averages from e-Nara Indicators (source: Bank of Korea ECOS) and
the October 2026 monthly average.

| Period | 10-year Korea Treasury Bond |
|---|---|
| 2020 average | 1.50% |
| 2021 average | 2.07% |
| 2022 average | 3.37% |
| 2023 average | 3.64% |
| 2024 average | 3.22% |
| 2025 average | 2.89% |
| October 2026 | 4.21% |

The 10-year Korea Treasury Bond yield, which had fallen to 2.89% in 2025,
has rebounded into the low 4% range in 2026, increasing upward pressure on
the future refinancing interest burden.

## Scenarios for the Debt-Stabilizing Primary Balance (pb*)

Using the fiscal-dynamics approximation Δb ≈ (r − g)b − pb, the primary
balance required to stabilize the debt ratio (Δb = 0),
pb* = ((r − g) / (1 + g)) × b*, was calculated for illustrative scenarios.
The illustrative values for actual 2024 (r−g = −2.98%p, b=48%) and 2025
(r−g = −1.51%p, b=49%) were −1.35% and −0.71% of GDP, respectively.

| Illustrative scenario (r / g) | r − g | pb* (b*=48% / 55% / 60%) |
|---|---|---|
| Accommodative (2.89% / 5.80%) | −2.91%p | −1.32% / −1.51% / −1.65% |
| Normalization (3.64% / 4.40%) | −0.76%p | −0.35% / −0.40% / −0.44% |
| Baseline (4.00% / 3.00%) | +1.00%p | +0.47% / +0.53% / +0.58% |
| Stress (4.50% / 2.50%) | +2.00%p | +0.94% / +1.07% / +1.17% |

Note: A positive (+) pb* means that a primary-balance surplus is needed to
maintain the debt ratio. These are illustrative scenario assumptions, not
official government projections.

## Implications of the Fiscal Rule (−3% / −2%) and the National Pension

### Connection with the Fiscal Rule — Primary Balance (pb) vs. Managed Fiscal Balance

The fiscal-rule proposal's managed-fiscal-balance deficit limit (−3%, and
−2% when the debt ratio exceeds 60%) includes government-bond interest
expenditure and excludes the balances of social-security funds. The
managed-fiscal-balance deficit in the 2026 budget (−3.9%) exceeds the
upper bound of the rule even in a phase where r − g is temporarily negative.

### National Pension Sustainability — Medium- and Long-Term Constraints after the 2025 Reform

The revised National Pension Act, effective January 2026, adjusts the
contribution rate (9%→13%, reached in 2033) and the nominal income
replacement rate (43%) and codifies the state's payment guarantee. The
fund-exhaustion date was extended from 2056 to 2064 (2071 under the assumed
5.5% return), but thereafter the benefit shortfall transfers to the general
account and to the D1/D2 fiscal burden.

## Public Data vs. the Scope Requiring an ECOS_API_KEY

### Items Confirmed from Public Web Data (no API key needed)

These include the history of Bank of Korea base-rate changes
(1999–November 2026), e-Nara Indicators annual-average 3- and 10-year Korea
Treasury Bond yields and CPI (2020–2025, and the October 2026 monthly
average), Bank of Korea national-accounts press releases (2024 finalized
and 2025 preliminary), the 2026 budget as finalized by the National
Assembly (D1 51.6%, managed fiscal balance −3.9%), and the key figures of
the National Pension Act revision.

### Items Requiring the User's ECOS_API_KEY

Full extraction of 200Y101 (nominal and real GDP growth rates for the
entire period) and 200Y111 (GDP deflator index), with the 2020 base-year
revision retroactively applied in full, and of the full daily and monthly
raw time series for 721Y001/817Y002, requires running the attached
`ecos_fiscal_research.py` with a personal ECOS_API_KEY environment variable.

```bash
export ECOS_API_KEY="발급받은_인증키"
python3 ecos_fiscal_research.py --start 2015 --end 2026 --out-dir ./ecos_out
# To verify the structure only, without an API key:
python3 ecos_fiscal_research.py --show-spec
```

## Sources

- Bank of Korea base-rate trend (list)
- e-Nara Indicators, market interest-rate trends (source: Bank of Korea ECOS)
- e-Nara Indicators, consumer-price inflation rate
- Bank of Korea, National Income in the Fourth Quarter and the Year 2025 (preliminary)
- Bank of Korea, National Accounts 2024 (finalized) and National Accounts 2025 (preliminary)
- Bank of Korea, Economic Outlook Report (November 2026)
- National Assembly Budget Office NABOSTATS Open API statistical codes
- 2026 Budget Deliberated and Finalized by the National Assembly (KDI Economic Education and Information Center)
- Ministry of Health and Welfare press release on the passage of the National Pension Act revision bill in the plenary session (March 20, 2025)
- Summary of the 2027 NABO Economic Outlook (2026–2030)
