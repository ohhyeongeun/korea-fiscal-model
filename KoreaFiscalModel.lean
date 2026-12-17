import Mathlib.Basic.Real.Basic
import Mathlib.Tactic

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

end KoreaFiscalModel
