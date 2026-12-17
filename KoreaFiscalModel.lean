import Mathlib.Basic.Real.Basic
import Mathlib.Tactic
import Mathlib.Topology.Algebra.Order.Field
import Mathlib.Analysis.SpecificLimits.Basic

namespace KoreaFiscalModel

/-! 1. 이산시간 국가채무 동학 -/
noncomputable def nextDebt (r g b pb : ℝ) : ℝ :=
  ((1 + r) / (1 + g)) * b - pb

theorem stationary_pb_iff (r g b pb : ℝ) (hg : 1 + g ≠ 0) :
    nextDebt r g b pb = b ↔ pb = ((r - g) / (1 + g)) * b := by
  unfold nextDebt
  constructor
  · intro h
    have h1 : pb = ((1 + r) / (1 + g)) * b - b := by linarith
    rw [h1]; field_simp [hg]; ring
  · intro h
    rw [h]; field_simp [hg]; ring

theorem positive_pb_needed_when_r_gt_g (r g b pb : ℝ)
    (hg : 0 < 1 + g) (hrg : g < r) (hb : 0 < b)
    (hstat : nextDebt r g b pb = b) : 0 < pb := by
  have hpb : pb = ((r - g) / (1 + g)) * b :=
    (stationary_pb_iff r g b pb (ne_of_gt hg)).mp hstat
  rw [hpb]
  have hdiff : 0 < r - g := by linarith
  positivity

/-! 2. 부과방식(PAYG) 연금 수지균형 및 단조성 -/
def paygRate (rep dep : ℝ) : ℝ := rep * dep

theorem payg_balance_iff (c rep w workers retirees : ℝ)
    (hw : w ≠ 0) (hwork : workers ≠ 0) :
    c * w * workers = rep * w * retirees ↔
      c = paygRate rep (retirees / workers) := by
  unfold paygRate
  constructor
  · intro h
    field_simp [hwork]
    have : c * workers = rep * retirees := by
      have := congrArg (fun x => x / w) h
      field_simp [hw] at this
      exact this
    linarith
  · intro h
    rw [h]; field_simp [hwork]

theorem payg_strict_mono_in_dep (rep d₁ d₂ : ℝ)
    (hrep : 0 < rep) (hd : d₁ < d₂) :
    paygRate rep d₁ < paygRate rep d₂ := by
  unfold paygRate
  exact mul_lt_mul_of_pos_left hd hrep

/-! 3. 적립기금 재귀식 및 수익률·보험료율 단조성 -/
def fundSeq (r c : ℝ) (W B : ℕ → ℝ) (F0 : ℝ) : ℕ → ℝ
  | 0 => F0
  | n + 1 => (1 + r) * fundSeq r c W B F0 n + c * W n - B n

theorem fund_mono (r₁ r₂ c₁ c₂ : ℝ) (W B : ℕ → ℝ) (F0 : ℝ)
    (hr1 : 0 ≤ 1 + r₁) (hr : r₁ ≤ r₂) (hc : c₁ ≤ c₂)
    (hW : ∀ n, 0 ≤ W n)
    (hpos : ∀ n, 0 ≤ fundSeq r₁ c₁ W B F0 n) :
    ∀ n, fundSeq r₁ c₁ W B F0 n ≤ fundSeq r₂ c₂ W B F0 n := by
  intro n
  induction n with
  | zero => exact le_rfl
  | succ k ih =>
    unfold fundSeq
    have h1 : (1 + r₁) * fundSeq r₁ c₁ W B F0 k ≤
              (1 + r₂) * fundSeq r₂ c₂ W B F0 k := by
      have hA := mul_le_mul_of_nonneg_left ih hr1
      have hB := mul_le_mul_of_nonneg_right
        (by linarith : 1 + r₁ ≤ 1 + r₂) (le_trans (hpos k) ih)
      exact le_trans hA hB
    have h2 : c₁ * W k ≤ c₂ * W k := mul_le_mul_of_nonneg_right hc (hW k)
    linarith

/-! 4. 채무 동학의 닫힌형 해와 수렴 (r < g 영역)

`q = (1+r)/(1+g)`로 두면 동학은 `b_{n+1} = q·b_n − pb`이다.
Blanchard(2019)의 r < g 논의는 `q < 1`인 경우에 해당하며,
이때 채무비율은 고정점으로 기하급수적으로 수렴한다. -/

/-- 고정된 기초재정수지 `pb` 하의 채무비율 경로. -/
def debtSeq (q pb b0 : ℝ) : ℕ → ℝ
  | 0 => b0
  | n + 1 => q * debtSeq q pb b0 n - pb

/-- 닫힌형 해: `b_n = q^n·b_0 − pb·(1 + q + … + q^{n-1})`. -/
theorem debtSeq_closed_form (q pb b0 : ℝ) (n : ℕ) :
    debtSeq q pb b0 n =
      q ^ n * b0 - pb * ∑ i ∈ Finset.range n, q ^ i := by
  induction n with
  | zero => simp [debtSeq]
  | succ k ih =>
    rw [Finset.sum_range_succ]
    show q * debtSeq q pb b0 k - pb = _
    rw [ih]
    have hgeom := geom_sum_mul q k
    have hmul : q * (∑ i ∈ Finset.range k, q ^ i) =
        (∑ i ∈ Finset.range k, q ^ i) - 1 + q ^ k := by
      have h := congrArg (fun x => x + (∑ i ∈ Finset.range k, q ^ i)) hgeom
      linarith [h]
    have hpow : q ^ (k + 1) = q * q ^ k := by ring
    rw [hpow]
    have h2 : pb * (q * (∑ i ∈ Finset.range k, q ^ i)) =
        pb * ((∑ i ∈ Finset.range k, q ^ i) - 1 + q ^ k) := by
      rw [hmul]
    nlinarith [h2]

/-- 고정점 `b* = −pb/(1−q)`로부터의 편차는 매기 `q`배로 축소된다. -/
theorem debtSeq_deviation (q pb b0 : ℝ) (hq : q ≠ 1) (n : ℕ) :
    debtSeq q pb b0 n - (-pb / (1 - q)) =
      q ^ n * (b0 - (-pb / (1 - q))) := by
  induction n with
  | zero => simp [debtSeq]
  | succ k ih =>
    show q * debtSeq q pb b0 k - pb - (-pb / (1 - q)) = _
    have h1 : (1 - q) ≠ 0 := sub_ne_zero.mpr (Ne.symm hq)
    have h2 : q * debtSeq q pb b0 k - pb - (-pb / (1 - q)) =
        q * (debtSeq q pb b0 k - (-pb / (1 - q))) := by
      field_simp [h1]; ring
    rw [h2, ih]; ring

/-- `|q| < 1` (특히 `0 ≤ q < 1`, 즉 `r < g`이고 `1+g > 0`)이면
채무비율은 고정점으로 수렴한다. -/
theorem debtSeq_tendsto (q pb b0 : ℝ) (hq : |q| < 1) :
    Filter.Tendsto (debtSeq q pb b0) Filter.atTop
      (nhds (-pb / (1 - q))) := by
  have hq1 : q ≠ 1 := by
    intro h; rw [h] at hq; simp at hq
  have hdev : ∀ n, debtSeq q pb b0 n =
      (-pb / (1 - q)) + q ^ n * (b0 - (-pb / (1 - q))) := by
    intro n
    have := debtSeq_deviation q pb b0 hq1 n
    linarith
  have hfun : debtSeq q pb b0 =
      fun n => (-pb / (1 - q)) + q ^ n * (b0 - (-pb / (1 - q))) :=
    funext hdev
  rw [hfun]
  have hpow : Filter.Tendsto (fun n : ℕ => q ^ n) Filter.atTop (nhds 0) :=
    tendsto_pow_atTop_nhds_zero_of_abs_lt_one hq
  have := (hpow.mul_const (b0 - (-pb / (1 - q))))
  simpa using tendsto_const_nhds.add this

/-- 편차의 절댓값 상한: 수렴 속도는 `|q|^n`에 비례한다. -/
theorem debtSeq_deviation_abs (q pb b0 : ℝ) (hq : q ≠ 1) (n : ℕ) :
    |debtSeq q pb b0 n - (-pb / (1 - q))| =
      |q| ^ n * |b0 - (-pb / (1 - q))| := by
  rw [debtSeq_deviation q pb b0 hq n, abs_mul, abs_pow]

/-! 5. Aaron 조건: 부과방식의 내재수익률

Samuelson(1958)·Aaron(1966): 안정 인구구조에서 PAYG의 내재수익률은
임금총액(wage bill) 증가율, 즉 인구증가율과 임금상승률의 합성이다.
자본수익률보다 높을 때 PAYG가 적립방식보다 유리하다. -/

/-- PAYG 내재수익률: 인구증가율 `n`, 임금상승률 `w`의 합성. -/
def paygImplicitReturn (n w : ℝ) : ℝ := (1 + n) * (1 + w) - 1

theorem paygImplicitReturn_eq (n w : ℝ) :
    paygImplicitReturn n w = n + w + n * w := by
  unfold paygImplicitReturn; ring

/-- Aaron 조건: PAYG가 적립방식(수익률 `r`)보다 유리한 것은
임금총액 증가율이 `r`을 초과할 때 그때만이다. -/
theorem aaron_condition (n w r : ℝ) :
    r < paygImplicitReturn n w ↔ r < n + w + n * w := by
  rw [paygImplicitReturn_eq]

/-- 인구가 감소(`n < 0`)하고 임금이 정체(`w = 0`)하면 내재수익률은 음수다.
저출생·고령화가 PAYG의 생물학적 이자율을 끌어내리는 경로의 형식화. -/
theorem paygImplicitReturn_neg_of_population_decline
    (n : ℝ) (hn : n < 0) :
    paygImplicitReturn n 0 < 0 := by
  unfold paygImplicitReturn; linarith

/-- 내재수익률은 인구증가율에 대해 엄격히 증가한다 (임금상승률 > −1 가정). -/
theorem paygImplicitReturn_strictMono_population
    (w n₁ n₂ : ℝ) (hw : -1 < w) (hn : n₁ < n₂) :
    paygImplicitReturn n₁ w < paygImplicitReturn n₂ w := by
  unfold paygImplicitReturn
  have : (1 + n₁) * (1 + w) < (1 + n₂) * (1 + w) :=
    mul_lt_mul_of_pos_right (by linarith) (by linarith)
  linarith

/-! 6. 안정화 기초재정수지의 민감도 (선형성) -/

/-- 부채비율 `b`를 안정화하는 기초재정수지 `pb*`. -/
noncomputable def pbStar (r g b : ℝ) : ℝ := ((r - g) / (1 + g)) * b

/-- `pb*`는 부채비율에 선형이다: 부채가 두 배면 필요 흑자도 두 배. -/
theorem pbStar_add_debt (r g b₁ b₂ : ℝ) :
    pbStar r g (b₁ + b₂) = pbStar r g b₁ + pbStar r g b₂ := by
  unfold pbStar; ring

theorem pbStar_smul_debt (r g b k : ℝ) :
    pbStar r g (k * b) = k * pbStar r g b := by
  unfold pbStar; ring

/-- 이자율 충격의 민감도: `r`이 `d`만큼 오르면 필요 흑자는
`d·b/(1+g)`만큼 늘어난다. 부채가 클수록 금리 충격에 취약하다. -/
theorem pbStar_rate_shock (r g b d : ℝ) :
    pbStar (r + d) g b - pbStar r g b = d / (1 + g) * b := by
  unfold pbStar; ring

/-- 성장률 충격의 민감도(부호): `g` 상승은 필요 흑자를 줄인다
(부채 양수, `1+g > 0`, 충격 후에도 `1+g+d > 0` 가정). -/
theorem pbStar_growth_shock_neg
    (r g b d : ℝ) (hb : 0 < b) (hd : 0 < d) (hr : -1 < r)
    (hg : 0 < 1 + g) (hgd : 0 < 1 + g + d) :
    pbStar r (g + d) b < pbStar r g b := by
  unfold pbStar
  have h1 : (r - (g + d)) / (1 + (g + d)) < (r - g) / (1 + g) := by
    have hden : (1 : ℝ) + (g + d) = 1 + g + d := by ring
    rw [hden, div_lt_div_iff₀ hgd hg]
    nlinarith [mul_pos hd (show (0:ℝ) < 1 + r by linarith)]
  exact mul_lt_mul_of_pos_right h1 hb

/-! 7. 기금 소진 시점의 단조성

`fund_mono`의 따름정리: 수익률·보험료율이 높은 시나리오에서 기금이
소진(≤ 0)됐다면 낮은 시나리오에서는 이미 소진됐어야 한다.
즉 수익률 제고는 소진 시점을 앞당길 수 없다. -/

theorem fund_exhaustion_mono
    (r₁ r₂ c₁ c₂ : ℝ) (W B : ℕ → ℝ) (F0 : ℝ)
    (hr1 : 0 ≤ 1 + r₁) (hr : r₁ ≤ r₂) (hc : c₁ ≤ c₂)
    (hW : ∀ n, 0 ≤ W n)
    (hpos : ∀ n, 0 ≤ fundSeq r₁ c₁ W B F0 n)
    (n : ℕ) (hexh : fundSeq r₂ c₂ W B F0 n ≤ 0) :
    fundSeq r₁ c₁ W B F0 n ≤ 0 :=
  le_trans (fund_mono r₁ r₂ c₁ c₂ W B F0 hr1 hr hc hW hpos n) hexh

/-- 소진되지 않음의 보존: 낮은 시나리오에서 기금이 양수이면
높은 시나리오에서도 양수다. -/
theorem fund_positive_mono
    (r₁ r₂ c₁ c₂ : ℝ) (W B : ℕ → ℝ) (F0 : ℝ)
    (hr1 : 0 ≤ 1 + r₁) (hr : r₁ ≤ r₂) (hc : c₁ ≤ c₂)
    (hW : ∀ n, 0 ≤ W n)
    (hpos : ∀ n, 0 ≤ fundSeq r₁ c₁ W B F0 n)
    (n : ℕ) (h : 0 < fundSeq r₁ c₁ W B F0 n) :
    0 < fundSeq r₂ c₂ W B F0 n :=
  lt_of_lt_of_le h (fund_mono r₁ r₂ c₁ c₂ W B F0 hr1 hr hc hW hpos n)

/-- `fund_mono`를 기간 `N`까지로 제한한 판: 낮은 시나리오의 기금이 `N` 이전까지만
음수가 아니어도 `N`까지의 단조성이 성립한다. -/
theorem fund_mono_upto (r₁ r₂ c₁ c₂ : ℝ) (W B : ℕ → ℝ) (F0 : ℝ)
    (hr1 : 0 ≤ 1 + r₁) (hr : r₁ ≤ r₂) (hc : c₁ ≤ c₂)
    (hW : ∀ n, 0 ≤ W n) (N : ℕ)
    (hpos : ∀ k < N, 0 ≤ fundSeq r₁ c₁ W B F0 k) :
    ∀ n ≤ N, fundSeq r₁ c₁ W B F0 n ≤ fundSeq r₂ c₂ W B F0 n := by
  intro n
  induction n with
  | zero => intro _; exact le_rfl
  | succ k ih =>
    intro hk
    have ihk := ih (by omega)
    have hk0 := hpos k (by omega)
    unfold fundSeq
    have h1 : (1 + r₁) * fundSeq r₁ c₁ W B F0 k ≤
              (1 + r₂) * fundSeq r₂ c₂ W B F0 k := by
      have hA := mul_le_mul_of_nonneg_left ihk hr1
      have hB := mul_le_mul_of_nonneg_right
        (by linarith : 1 + r₁ ≤ 1 + r₂) (le_trans hk0 ihk)
      exact le_trans hA hB
    have h2 : c₁ * W k ≤ c₂ * W k := mul_le_mul_of_nonneg_right hc (hW k)
    linarith

/-- 소진 시점의 단조성(가정 없는 판): 수익률·보험료율이 높은 시나리오의 기금이
`N`기에 소진(≤ 0)됐다면, 낮은 시나리오의 기금은 `N`기 이전 또는 그때 이미
소진됐다. 즉 수익률·보험료율 제고는 소진 시점을 앞당기지 않는다. -/
theorem fund_exhaustion_earlier (r₁ r₂ c₁ c₂ : ℝ) (W B : ℕ → ℝ) (F0 : ℝ)
    (hr1 : 0 ≤ 1 + r₁) (hr : r₁ ≤ r₂) (hc : c₁ ≤ c₂)
    (hW : ∀ n, 0 ≤ W n) (N : ℕ)
    (hexh : fundSeq r₂ c₂ W B F0 N ≤ 0) :
    ∃ m ≤ N, fundSeq r₁ c₁ W B F0 m ≤ 0 := by
  by_contra h
  push Not at h
  have hmono := fund_mono_upto r₁ r₂ c₁ c₂ W B F0 hr1 hr hc hW N
    (fun k hk => (h k hk.le).le) N le_rfl
  linarith [h N le_rfl]

end KoreaFiscalModel
