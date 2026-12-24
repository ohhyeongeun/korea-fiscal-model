import Mathlib

/-!
# 정책 제안 재검토를 위한 형식화

`paper/policy-review.md`의 4절에서 쓰는 정리들이다.
저장소 본체(`KoreaFiscalModel.lean`)와 따로 빌드되도록 자기완결적으로 썼다.

1. 적자 준칙 아래 국가채무비율의 수렴점과 수렴 (재정준칙 청원 1-A)
2. 채무비율 목표와 맞는 적자 상한의 필요충분조건 (1-A)
3. 급여를 줄이는 자동조정이 기금 소진을 앞당기지 않는다는 단조성 (연금 청원 1-B)

형식화가 보장하는 것은 계산식과 그 성질뿐이다. 입력 수치(성장률, 적자비율)가
맞는지, 정책이 실제로 효과가 있는지는 보장하지 않는다.
-/

namespace PolicyReview

/-! ## 1. 적자 준칙 아래 국가채무비율 동학

`b`는 국가채무/GDP, `g`는 명목 GDP 성장률, `d`는 채무로 메우는 적자/GDP이다.
한 해 뒤 채무비율은 `b / (1 + g) + d`이다. (관리재정수지 적자와 채무 증가분은
같지 않으므로, `d`는 "채무 증가로 이어지는 적자"로 읽는다.) -/

/-- 적자비율 `d`가 일정할 때 채무비율 경로. -/
noncomputable def debtPath (g d b0 : ℝ) : ℕ → ℝ
  | 0 => b0
  | n + 1 => debtPath g d b0 n / (1 + g) + d

/-- 적자비율 `d`가 계속될 때 채무비율이 수렴하는 값 `d·(1+g)/g`. -/
noncomputable def steadyDebt (g d : ℝ) : ℝ := d * (1 + g) / g

/-- `steadyDebt`는 동학의 고정점이다. -/
theorem steadyDebt_fixed (g d : ℝ) (hg : g ≠ 0) (hg1 : 1 + g ≠ 0) :
    steadyDebt g d / (1 + g) + d = steadyDebt g d := by
  unfold steadyDebt
  field_simp
  try ring

/-- 고정점에서의 편차는 해마다 `1/(1+g)`배로 줄어든다. -/
theorem debtPath_deviation (g d b0 : ℝ) (hg : g ≠ 0) (hg1 : 1 + g ≠ 0) (n : ℕ) :
    debtPath g d b0 n - steadyDebt g d =
      (1 / (1 + g)) ^ n * (b0 - steadyDebt g d) := by
  induction n with
  | zero => simp [debtPath]
  | succ k ih =>
    have hfix := steadyDebt_fixed g d hg hg1
    have h : debtPath g d b0 (k + 1) - steadyDebt g d =
        (debtPath g d b0 k - steadyDebt g d) / (1 + g) := by
      show debtPath g d b0 k / (1 + g) + d - steadyDebt g d = _
      rw [sub_div]
      linarith [hfix]
    rw [h, ih]
    ring

/-- 명목성장률이 양수이면, 처음 채무비율이 얼마든 채무비율은
`d·(1+g)/g`로 수렴한다. 적자 상한만 있는 준칙은 채무비율을 이 값까지
끌어올리는 것을 막지 못한다. -/
theorem debtPath_tendsto (g d b0 : ℝ) (hg : 0 < g) :
    Filter.Tendsto (debtPath g d b0) Filter.atTop (nhds (steadyDebt g d)) := by
  have h1 : (0 : ℝ) < 1 + g := by linarith
  have hq : |1 / (1 + g)| < 1 := by
    rw [abs_of_pos (div_pos one_pos h1), div_lt_one h1]
    linarith
  have hpow := tendsto_pow_atTop_nhds_zero_of_abs_lt_one hq
  have hdev : debtPath g d b0 =
      fun n => steadyDebt g d + (1 / (1 + g)) ^ n * (b0 - steadyDebt g d) := by
    funext n
    have := debtPath_deviation g d b0 (ne_of_gt hg) (ne_of_gt h1) n
    linarith
  rw [hdev]
  simpa using tendsto_const_nhds.add (hpow.mul_const (b0 - steadyDebt g d))

/-- 채무비율 목표 `B`와 맞는 적자 상한: 수렴점이 `B` 이하인 것은
`d ≤ B·g/(1+g)`일 때 그때만이다. -/
theorem steadyDebt_le_iff (g d B : ℝ) (hg : 0 < g) :
    steadyDebt g d ≤ B ↔ d ≤ B * g / (1 + g) := by
  unfold steadyDebt
  have h1 : (0 : ℝ) < 1 + g := by linarith
  rw [div_le_iff₀ hg, le_div_iff₀ h1]

/-- 수치 예: 명목성장률 4%에서 적자 3%가 계속되면 채무비율은 78%로 수렴한다. -/
theorem three_percent_rule_at_four_percent_growth :
    steadyDebt (4 / 100) (3 / 100) = 78 / 100 := by
  unfold steadyDebt
  norm_num

/-- 수치 예: 명목성장률 4%에서 채무비율 48%를 지키려면
채무로 메우는 적자가 GDP의 6/325(약 1.85%) 이하여야 한다. -/
theorem deficit_to_hold_48_percent :
    (48 / 100 : ℝ) * (4 / 100) / (1 + 4 / 100) = 6 / 325 := by
  norm_num

/-! ## 2. 적립기금 재귀식과 급여 자동조정 -/

/-- 적립기금: 수익률 `r`, 보험료율 `c`, 임금총액 `W n`, 급여지출 `B n`. -/
def fundSeq (r c : ℝ) (W B : ℕ → ℝ) (F0 : ℝ) : ℕ → ℝ
  | 0 => F0
  | n + 1 => (1 + r) * fundSeq r c W B F0 n + c * W n - B n

/-- 급여지출이 해마다 같거나 적으면(`B₂ ≤ B₁`) 기금은 해마다 같거나 많다. -/
theorem fund_mono_benefit (r c : ℝ) (W B₁ B₂ : ℕ → ℝ) (F0 : ℝ)
    (hr : 0 ≤ 1 + r) (hB : ∀ n, B₂ n ≤ B₁ n) :
    ∀ n, fundSeq r c W B₁ F0 n ≤ fundSeq r c W B₂ F0 n := by
  intro n
  induction n with
  | zero => exact le_rfl
  | succ k ih =>
    show (1 + r) * fundSeq r c W B₁ F0 k + c * W k - B₁ k ≤
        (1 + r) * fundSeq r c W B₂ F0 k + c * W k - B₂ k
    have h1 := mul_le_mul_of_nonneg_left ih hr
    linarith [hB k]

/-- 급여를 줄이는 자동조정이 있는 경로에서 기금이 어느 해 소진됐다면,
자동조정이 없는 경로에서도 그해에 이미 소진됐다. 즉 급여 자동조정은
소진 시점을 앞당기지 않는다. (얼마나 늦추는지는 조정 폭에 달려 있고,
이 정리는 그 크기를 말하지 않는다.) -/
theorem fund_exhaustion_benefit (r c : ℝ) (W B₁ B₂ : ℕ → ℝ) (F0 : ℝ)
    (hr : 0 ≤ 1 + r) (hB : ∀ n, B₂ n ≤ B₁ n) (n : ℕ)
    (h : fundSeq r c W B₂ F0 n ≤ 0) : fundSeq r c W B₁ F0 n ≤ 0 :=
  le_trans (fund_mono_benefit r c W B₁ B₂ F0 hr hB n) h

end PolicyReview
