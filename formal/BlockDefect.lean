import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/- Composition of two affine maps over integers,
   with denominators represented by P and Q and a cleared relation. -/
theorem blockDefectComposition (A B C E P Q n x : ℤ)
    (h : P * x = A * n + B) :
    (P * Q - C * A) * n - (C * B + P * E) =
      Q * ((P - A) * n - B) + P * ((Q - C) * x - E) := by
  linear_combination (C - Q) * h

/- Every fixed finite modulus can be preserved along a growing affine prefix.
   This identity is a building block; admissibility and inequality are separate. -/
theorem affineWitness (M t : ℤ) :
    3 * (2 * M * t - 1) + 1 = 2 * (3 * M * t - 1) := by ring
