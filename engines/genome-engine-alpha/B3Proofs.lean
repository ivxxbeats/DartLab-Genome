-- Standalone kernel-checked baseline; not extracted Mathlib corpus.
theorem genome_add_zero (n : Nat) : n + 0 = n := Nat.add_zero n
theorem genome_add_comm (a b : Nat) : a + b = b + a := Nat.add_comm a b
theorem genome_mul_comm (a b : Nat) : a * b = b * a := Nat.mul_comm a b
#print axioms genome_add_zero
#print axioms genome_add_comm
#print axioms genome_mul_comm
