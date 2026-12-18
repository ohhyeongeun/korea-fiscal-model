[한국어](README.md) | [English](README.en.md) | [简体中文](README.zh.md)

# Korea Fiscal Model

An open-source research repository that organizes the numerical basis and
financial dynamics of South Korea's fiscal rules, National Pension, and
low-fertility policies, and formalizes the core dynamic equations in
Lean 4 + Mathlib.

## Contents

- `KoreaFiscalModel.lean` — Lean 4 formalization
  1. Discrete-time government debt dynamics: the necessary and sufficient
     condition for the primary balance required to stabilize the debt ratio,
     `pb* = ((r − g) / (1 + g)) · b*`, and the theorem that a positive
     primary surplus is required when `r > g`
  2. Pay-as-you-go (PAYG) pension balance: required contribution rate =
     income replacement rate × dependency ratio, and strict monotonicity
     with respect to the dependency ratio
  3. The reserve-fund recurrence and monotonicity with respect to the rate
     of return and the contribution rate, and monotonicity of the
     exhaustion date
  4. The closed-form solution of the debt dynamics and convergence to the
     fixed point when `|q| < 1` (r < g)
  5. The Aaron condition: the PAYG implicit rate of return = the growth
     rate of the total wage bill, and its negativity under population decline
  6. Linearity of the stabilizing primary balance and its sensitivity to
     interest-rate/growth shocks
- `proposal.md` — the numerical basis from official announcements in
  2025–2026, sensitivity calculations, and a reinterpretation in light of
  advanced scholarship (Blanchard's r−g, IMF fiscal rules and DSA,
  NDC and automatic adjustment, and the evidence on low fertility)
- `ecos-rg-research.md` — research on interest-rate–growth-rate (r−g)
  dynamics and fiscal sustainability based on the Bank of Korea's ECOS:
  ECOS statistical-code mapping (200Y101, 200Y111, 721Y001, 817Y002, etc.),
  macroeconomic indicators for 2020–2026, pb* scenarios, and implications
  for fiscal rules and the National Pension
- `ecos_fiscal_research.py` — a script that collects raw time series from
  the ECOS Open API and computes r−g and pb*. Run it with a personal
  `ECOS_API_KEY` set as an environment variable (`--show-spec` prints only
  the code table, without an API key)

## Verification

Compilation is verified in a Lean 4 (v4.35.0-rc2) + Mathlib environment.

```bash
lake env lean KoreaFiscalModel.lean
```

## Key figures (official announcements, 2025–2026)

- National Pension exhaustion: 2071, assuming the reform (13%·43%) and a
  5.5% rate of return
- Government debt/GDP in the 2027 plan: 48.3%
- Total fertility rate in 2025: 0.80 children
- Projected interest costs/GDP in 2030: 1.5%

See `proposal.md` for detailed sources and scenario tables.

## License

Apache-2.0
