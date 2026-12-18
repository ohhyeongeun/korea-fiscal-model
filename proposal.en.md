[한국어](proposal.md) | [English](proposal.en.md) | [README (English)](README.en.md)

# Numerical Basis and Financial-Model Supplement for South Korea's Fiscal Rules, National Pension, and Low-Fertility Policies

This supplements the proposal with figures from official announcements in
2025–2026 and organizes the specification of the Lean 4 formalization
(`KoreaFiscalModel.lean`) of government-debt and pension dynamics.

- 2071: National Pension exhaustion (reform + assumed 5.5% rate of return)
- 48.3%: government debt/GDP in the 2027 plan
- 0.80 children: total fertility rate in 2025
- 1.5%: projected interest costs/GDP in 2030

## The 2025 National Pension Revision and Return Sensitivity

The National Pension Act, revised on March 20, 2025, raises the contribution
rate by 0.5 percentage points each year from 2026 to 13% in 2033, and
temporarily raises the income replacement rate to 43%. It also introduces a
childbirth credit for the first child (12 months), abolishes the 50-month
cap, and codifies the state's payment guarantee.

| Scenario (basis: 2023 population projection) | Exhaustion year | Peak required contribution rate | Lifetime benefit-to-contribution ratio* |
|---|---|---|---|
| Existing (9%·40%, 4.5% return) | 2056 | 36.6% (2079) | 2.20× |
| Reform (13%·43%, 4.5% return) | 2064 | ― | 1.68× |
| Reform (13%·43%, 5.5% return) | 2071 | 39.2% (2079) | 1.68× |
| Reform + credits (childbirth 12 months · military service 12 months) | ― | ― | 1.75× |

*Based on a new average-income subscriber in 2026 (2025 A-value of
3.09 million won, 40 years of contributions and 25 years of benefits, in
2025 present value). Calculated from the total contributions and total
pension amount in the National Pension Service FAQ.

The National Pension Service explains that raising the fund's investment
return by 1 percentage point has the same fiscal effect as raising the
contribution rate by 2 percentage points. By contrast, the National
Assembly Budget Office (NABO, June 2025) estimated that even after the
reform, exhaustion would occur in 2065 (2073 with a return 1 percentage
point higher), and that unfunded liabilities of 1,820 trillion won
(including future subscribers; a decrease of 669 trillion won from the
existing system) would remain. KDI has proposed, as an alternative,
separating out a fully funded new pension with an expected
benefit-to-contribution ratio of around 1, arguing that parametric
adjustments alone make it difficult to prevent intergenerational transfers.

## Government Debt, Interest Burden, and a Comparison of Fiscal Rules

### The Government's 2027 Plan and Medium-Term Plan

For 2027, total revenue is 880.8 trillion won and total expenditure is
820.9 trillion won (+12.8%). The managed fiscal balance is presented as
△0.1% and government debt as 48.3% of GDP, with a goal of managing the
balance within △3.0% by 2030.

### NABO's 2026–2030 Outlook

Government debt is projected to increase from 1,413.7 trillion won (43.3%)
in 2026 to 1,711.4 trillion won (42.5%) in 2030. However, NABO analyzed
that mandatory welfare expenditure could be 51.9 trillion won larger than
in the government plan, widening the 2030 deficit to △92.1 trillion won.

※ The 2026 government debt/GDP ratio differs between the budget plan
(51.6%) and NABO's medium-term outlook (43.3%) because of differences in
the timing of the nominal GDP basis. Average Korea Treasury Bond yields in
2025 were around 2.57% for the 3-year bond and 2.89% for the 10-year bond,
and government-bond interest costs relative to GDP are projected to rise
from 1.3% in 2026 to 1.5% (over 50 trillion won) in 2030.

| Category | Fiscal-deficit limit | Government-debt criterion | Features and recent changes |
|---|---|---|---|
| EU fiscal rules | 3.0% of GDP | 60.0% of GDP | Corrective recommendations and fiscal adjustment paths apply when exceeded |
| German debt brake | Structural 0.35% | Constitution (Basic Law) | March 2025 agreement on a defense-spending exception (the portion exceeding 1% of GDP) and an infrastructure fund |
| South Korea (under promotion / target) | Managed balance △3.0% | Managed in the high 40% range | Operated as a target under the medium-term plan (legislation still under discussion) |

## Low-Fertility Budget Structure and Evaluation Indicators (KPIs)

According to the National Data Service (August 2026), the number of births
in 2025 rebounded to 254,300 (+6.7%), and the total fertility rate to 0.80
children (+0.05 children). However, clear areas for improvement are found
in the budget structure and execution efficiency.

- South Korean in-kind benefits (childcare and education, 2022): 1.26% of GDP
- OECD average cash benefits: approximately 1.12–1.30%
- South Korean cash benefits (family and parental leave, 2022): 0.39%

Sources: Korea Institute for Health and Social Affairs (November 2025) and
the Federation of Korean Industries (2024). The Korea Institute for Health
and Social Affairs estimated that an additional 27–32 trillion won would be
needed for cash benefits to reach the OECD average by 2030.

- Delivery-system efficiency: NABO (July 2026) pointed out that, within
  the 2026 child-care support budget (597.8 billion won), full-day infant
  care reached only 793 households against a plan of 2,500 households, and
  that the conversion rate of active care workers (16.4% in 2025) had
  fallen, making improvement of the supply structure urgent.
- Correction for double counting: simply summing central, metropolitan,
  and city/county/district budgets counts national funds (such as the
  parental benefit) two or three times, so performance evaluation needs to
  be based on net fiscal input.
- Proposed ROI KPIs: ① the elasticity of changes in the total fertility
  rate and the fertility rate among married couples per unit of net budget
  (1 trillion won), ② the childcare-service fulfillment rate (actual
  matches relative to applications) and waiting days, and ③ the
  employment-retention rate three years after reduced working hours during
  child-rearing and prevention of career interruption.

## Financial-Dynamics Framework and Lean 4 Formalization

In the discrete-time government-debt dynamics equation
`b_{t+1} = ((1+r)/(1+g))·b_t − pb_t`, the primary balance required to
stabilize the debt ratio (`b_{t+1}=b_t`) is `pb* = ((r−g)/(1+g))·b*`.
Below is an illustrative sensitivity calculation substituting, among other
things, the debt ratio in the 2027 plan (48.3%). The figures were checked
with Python (−0.516, 0.000, +0.703, +0.874).

| Scenario (illustrative calculation) | Interest rate r | Nominal growth g | Primary balance pb* required for stabilization |
|---|---|---|---|
| Baseline (2025 10-year Korea Treasury Bond) | 2.89% | 4.00% | −0.52%p |
| Neutral (r = g) | 3.50% | 3.50% | 0.00%p |
| High-interest-rate, low-growth stress | 4.50% | 3.00% | +0.70%p |
| High-debt (b=60%) stress | 4.50% | 3.00% | +0.87%p |

The Lean 4 formalization (`KoreaFiscalModel.lean`) has been verified to
compile in a Lean v4.35.0-rc2 + Mathlib environment. The core theorems are
the necessary and sufficient condition for the debt-stabilizing primary
balance, the need for a positive primary surplus when `r > g`, PAYG balance
and monotonicity, and the monotonicity of the reserve-fund recurrence with
respect to the rate of return and the contribution rate.

## Reinterpretation in Light of Advanced Scholarship (supplemented December 2026)

### 1. r−g Dynamics and Debt Sustainability: After Blanchard

The core of Blanchard (2019, AEA presidential address) is that if
`r < g`, the debt ratio stabilizes on its own without a primary surplus.
This repository's `debtSeq_tendsto` theorem formalizes this: with
`q=(1+r)/(1+g)`, if `|q|<1`, the debt ratio converges geometrically to the
fixed point `−pb/(1−q)`, and the deviation shrinks by a factor of `|q|`
each period (`debtSeq_deviation_abs`). However, the common understanding
in recent discussion is that the `r−g` gap has narrowed with the rise in
real interest rates since 2022, and Blanchard himself distinguishes in a
recent piece that "stable debt is low-cost, but debt that keeps growing
without a prospect of stabilization is dangerous" (Paris School of
Economics, 2026). Implications for South Korea: the baseline scenario's
`pb*=−0.52%p` is a conditional conclusion valid only while `r<g` holds,
and, as the `pbStar_rate_shock` theorem shows, the increase in the required
surplus from an interest-rate shock is proportional to the debt ratio, so
the fiscal cost of the same shock grows as debt accumulates.

The IMF's Sovereign Risk and Debt Sustainability Framework for market-access
countries (SRDSF, 2022 guidance) combines a deterministic path with a
probabilistic fan chart and gross financing needs. In this framework, this
proposal's single sensitivity table corresponds to a "deterministic
stress"; the next step is a probabilistic debt path assuming a joint
distribution of shocks to `r, g, pb`, looking not only at the debt ratio
but also at the maturity structure and interest costs/GDP (projected at
1.5% in 2030). (The fan-chart methodology itself has been a standard
technique since Celasun, Debrun, and Ostry (2006).)

### 2. The Frontier of Fiscal-Rule Design: The IMF 2025 Dataset

Alonso et al. (IMF WP/25/198, September 2025) report, based on a revised
database covering more than 120 countries and 54 fiscal councils, that as
of 2024 two-thirds of fiscal rules had escape clauses (double the share in
2000), and that more than two-thirds of countries revised their rules
between 2020 and 2024. The key lessons are (i) combining a debt anchor with
an operational target (such as an expenditure path), (ii) specifying the
triggering and return (correction) mechanisms of escape clauses, and
(iii) monitoring by an independent fiscal council; empirical results are
also presented showing that a well-designed correction mechanism can
persistently lower government-bond spreads by about 25% (IMF PFM blog,
December 2025). In its new 2024 framework, the EU introduced country-specific
medium-term expenditure paths and adjustment periods based on debt
sustainability analysis (DSA), and in 2025 it activated national escape
clauses for defense spending. Implications for South Korea: numerical
targets alone — "a managed balance of △3.0% and debt in the high 40%
range" — are not enough; the credibility of the rule requires that the
conditions for triggering exceptions, the return path, and an independent
verification body (such as a strengthened role for NABO) be included
together in the legislation. The message of the IMF index is that the
"strength of the rule (legal basis, monitoring, enforcement, and
flexibility)," rather than the numerical limit, correlates with fiscal
discipline.

### 3. The Frontier of Pension Reform: The Aaron Condition, NDC, and Automatic Adjustment

Under the condition of Samuelson (1958) and Aaron (1966), the implicit
rate of return of PAYG is the growth rate of the total wage bill (the
population growth rate plus the wage growth rate), and only when this
exceeds the return on capital does PAYG raise intergenerational welfare
relative to a funded system. This repository's `aaron_condition` and
`paygImplicitReturn_neg_of_population_decline` theorems formalize that the
implicit rate of return can become negative when the population declines.
In an environment like South Korea's, where population growth is negative
and wage growth is slowing, the Aaron condition is difficult to satisfy,
so the gap in benefit-to-contribution ratios across generations in a
structure with a large pay-as-you-go component (a lifetime ratio of 1.68×
even after the reform) remains structurally.

OECD *Pensions at a Glance 2025* (November 27, 2025) recommends, in
preparation for a low-fertility future given the uncertain effectiveness
of policies to restore fertility, introducing automatic adjustment
mechanisms that link benefits to proxy variables such as total
contributions, the total wage bill, and the number of subscribers. The
notional defined contribution (NDC) systems of Sweden, Italy, Poland, and
Latvia link contributions and benefits and adjust automatically to life
expectancy, but, as Magnani (2022) shows, NDC alone does not guarantee
sustainability; benefit-calculation rules that align the implicit rate of
return with the growth rate of the total wage bill and automatic balancing
mechanisms are also needed. On the funded side, auto-enrolment is
spreading: as of the end of 2024, seven OECD countries operated national
systems, and Ireland was set to introduce one in 2026 (OECD 2025).
Implications for South Korea: the next reform agenda is that the 2025
reform (13%·43%) stopped at parametric adjustments and lacks an automatic
adjustment mechanism, and that expanding auto-enrolment in retirement
pensions could serve as a complement on the funded side. The
`fund_exhaustion_mono` theorem shows that raising the rate of return cannot
bring the exhaustion date forward, but this is only monotonicity and does
not mean that exhaustion itself is prevented — even under the assumed 5.5%
return, exhaustion is merely postponed to 2071.

From a generational-accounting perspective, unfunded pension liabilities
(NABO estimate: 1,820 trillion won), rather than explicit government debt
(48.3%), are the main body of fiscal sustainability. Recent research on
South Korea's fiscal sustainability (QMUL WP 1001, June 2026) likewise
presents securing "fiscal headway" and smoothing the burden across
generations as central, and recommends separating legacy liabilities from
the rules for future accrual. This is in the same direction as KDI's
proposal to separate the new and old pensions.

### 4. Evidence on Low-Fertility Policy: Care and Time over Cash

The OECD's analysis of South Korea (2025) points out that family spending
rose from 0.1% of GDP (1998) to 1.8% (2023) and ECEC participation among
children aged 0–2 reaches about two-thirds, but that housing costs and
private-education costs remain barriers, and that parental-leave
eligibility is limited to 46% of mothers and 71% of fathers among parents
of children born in 2024, making coverage of non-regular workers and the
self-employed a task. The common conclusion of the international evidence
is that cash bonuses mainly change the timing of childbirth (tempo) and do
not greatly change the final number of children (quantum), and that lasting
effects come from a combination of childcare supply, leave, and predictable
support. The prevailing interpretation is likewise that South Korea's 2025
fertility rebound (0.80 children) reflects compositional effects — the
echo-boom cohort and the post-COVID rebound in marriages — so it should
not be concluded to be a policy achievement (caution regarding unverified
causal claims). This proposal's ROI KPIs should be reinterpreted in line
with this evidence structure, placing weight on supply and time indicators
such as the childcare fulfillment rate, waiting days, and the
employment-retention rate during child-rearing, rather than on expanding
cash benefits.

### How the Conclusions Change

Applying advanced scholarship modifies the existing conclusions in three
ways. First, the debt-stabilization headroom (`pb*<0`) is conditional on
`r<g`, and the cost of an interest-rate shock grows in proportion to debt,
so the rule must combine numerical limits with exceptions, return paths,
and independent monitoring. Second, the success or failure of pension
reform depends not on the contribution-rate number but on the design of
automatic adjustment mechanisms and the funded side (auto-enrolment) in an
environment where the Aaron condition is broken. Third, the low-fertility
budget should be evaluated by the delivery-system efficiency of care supply
and time policies rather than by cash expansion, and causal interpretations
of the fertility rebound should be withheld.

## Sources

- National Pension Service — Pension Reform FAQ (2025 revised act, fiscal outlook, lifetime contributions)
- National Assembly Budget Office (NABO) — Analysis of the Fiscal and Policy Effects of the 2025 Revision of the National Pension Act (June 9, 2025)
- KDI — Structural Reform of the National Pension (KDI FOCUS, February 2024)
- Ministry of Planning and Budget — 2027 Budget Plan and 2026–2030 National Fiscal Management Plan (September 8, 2026)
- National Assembly Budget Office (NABO) — 2026–2030 NABO Medium-Term Fiscal Outlook (October 30, 2026)
- Yonhap News — Outlook for Deficit Debt and Interest Costs in 2030 (September 6, 2026)
- e-Nara Indicators — Market Interest Rate Trends (average 3-, 5-, and 10-year Korea Treasury Bonds)
- Chosun Ilbo Weekly Biz — Germany's Debt Brake (0.35%) and the 2025 Revision (March 13, 2025)
- JoongAng Ilbo — Germany's Defense-Spending Exception and Special Infrastructure Fund, and the EU Fiscal Rules (3%·60%) (March 17, 2025)
- National Data Service · KDI EIEC — 2025 Birth Statistics (August 26, 2026)
- Korea Institute for Health and Social Affairs · KDI EIEC — Analysis of the Family Area in OECD Social Expenditure (November 11, 2025)
- National Assembly Budget Office (NABO) — Improvement Measures for the Child-Care Support Program to Overcome Low Fertility (July 10, 2026)
- Reform Research Institute — Analysis of Double Counting in Low-Fertility and Child-Rearing Budgets (October 20, 2026)
- Blanchard, O. — Public Debt and Low Interest Rates, AEA Presidential Address (2019); How worried should we be about high public debt?, Paris School of Economics (2026). https://www.parisschoolofeconomics.eu/app/uploads/2026/01/TRIBUNE_Blanchard_EN.pdf
- Alonso et al. — Fiscal Rules and Fiscal Councils: Recent Trends and Revisions since the Pandemic, IMF WP/25/198 (September 2025). https://www.imf.org/-/media/files/publications/wp/2025/english/wpiea2025198-source-pdf.pdf
- IMF PFM Blog — Fiscal Rules and Fiscal Councils (December 2025). https://blog-pfm.imf.org/en/pfmblog/2025/12/fiscal-rules-and-fiscal-councils
- IMF — Staff Guidance Note on the Sovereign Risk and Debt Sustainability Framework for Market Access Countries (2022)
- Samuelson, P. (1958); Aaron, H. (1966) — original sources on the PAYG implicit rate of return and the Aaron condition
- Magnani, R. — What Has Gone Wrong in the Design of PAYG Systems?, Revue économique 73 (2022). https://shs.cairn.info/article/E_RECO_733_0429?lang=en
- OECD — Pensions at a Glance 2025 (November 27, 2025). https://www.oecd.org/en/publications/pensions-at-a-glance-2025_e40274c1-en.html
- OECD — Exploring Korea's Fertility, Work, and Family Policy Trends (2025). https://www.oecd.org/en/publications/exploring-korea-s-fertility-work-and-family-policy-trends_1155864e-en/full-report/policy-increasingly-supports-families-but-housing-and-private-education-costs-remain-barriers-to-having-more-children_b4f91dca.html
- Lee, K. K. — Structural Reforms to Enhance the Sustainability and Intergenerational Equity of the National Pension System, KDI Journal of Economic Policy 47(1) (2025). https://kdijep.org/v.47/1/67/Structural+Reforms+to+Enhance+the+Sustainability+and+Intergenerational+Equity+of+the+National+Pension+System%E2%80%A0
- Fiscal Sustainability for the Republic of Korea, QMUL Working Paper No. 1001 (June 2026). https://www.qmul.ac.uk/sef/media/econ/research/workingpapers/2026/wp1001.pdf
