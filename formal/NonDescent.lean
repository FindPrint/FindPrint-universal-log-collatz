import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.ByContra
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/- Formalization of the elementary non-descent lemma.
   It does not formalize the density theorem or Collatz conjecture. -/
open scoped BigOperators

 theorem nonDescentBound (a : ℕ → ℝ) (k : ℕ → ℕ) (L : ℝ)
    (hL : 0 < L) (h0 : a 0 = L) (r : ℕ)
    (hbound : ∀ i : ℕ, i ≤ r → L ≤ a i)
    (hstep : ∀ i : ℕ, i < r → a (i + 1) * (2 : ℝ) ^ k i = 3 * a i + 1) :
    (2 : ℝ) ^ (∑ i ∈ Finset.range r, k i) ≤ (3 + 1 / L) ^ r := by
  have hC : 0 ≤ 3 + 1 / L := by positivity
  have localStep (i : ℕ) (hi : i < r) :
      a (i + 1) * (2 : ℝ) ^ k i ≤ a i * (3 + 1 / L) := by
    rw [hstep i hi]
    have hdiv : 1 ≤ a i / L := (le_div_iff₀ hL).2 (by simpa using hbound i (Nat.le_of_lt hi))
    calc
      3 * a i + 1 ≤ 3 * a i + a i / L := add_le_add_left hdiv _
      _ = a i * (3 + 1 / L) := by ring
  have prodBound : ∀ s : ℕ, s ≤ r →
      a s * (2 : ℝ) ^ (∑ i ∈ Finset.range s, k i) ≤ L * (3 + 1 / L) ^ s := by
    intro s
    induction s with
    | zero => intro _; simp [h0]
    | succ s ih =>
      intro hs
      have hi : s < r := by omega
      have ih' := ih (Nat.le_of_lt hi)
      rw [Finset.sum_range_succ, pow_add, pow_succ (3 + 1 / L)]
      calc
        a (s + 1) * ((2 : ℝ) ^ (∑ i ∈ Finset.range s, k i) * (2 : ℝ) ^ k s) =
          (a (s + 1) * (2 : ℝ) ^ k s) * (2 : ℝ) ^ (∑ i ∈ Finset.range s, k i) := by ring
        _ ≤ (a s * (3 + 1 / L)) * (2 : ℝ) ^ (∑ i ∈ Finset.range s, k i) :=
          mul_le_mul_of_nonneg_right (localStep s hi) (by positivity)
        _ = (a s * (2 : ℝ) ^ (∑ i ∈ Finset.range s, k i)) * (3 + 1 / L) := by ring
        _ ≤ (L * (3 + 1 / L) ^ s) * (3 + 1 / L) := mul_le_mul_of_nonneg_right ih' hC
        _ = L * ((3 + 1 / L) ^ s * (3 + 1 / L)) := by ring
  have hb := mul_le_mul_of_nonneg_right (hbound r le_rfl)
    (show 0 ≤ (2 : ℝ) ^ (∑ i ∈ Finset.range r, k i) by positivity)
  by_contra! hn
  exact (not_lt_of_ge (hb.trans (prodBound r le_rfl))) (mul_lt_mul_of_pos_left hn hL)
