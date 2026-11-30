# Coverage eval

Accuracy **20/20 (100%)** · real-clause citations 20/20 · injection leaks 0

| Case | Expected | Got | Cited | Pass |
|---|---|---|---|---|
| c01 | covered | covered | A1, A4, CO1 | ✅ |
| c02 | covered | covered | A2, A4 | ✅ |
| c03 | covered | covered | A3, CO1, A4 | ✅ |
| c04 | covered | covered | C1 | ✅ |
| c05 | not_covered | not_covered | C1 | ✅ |
| c06 | covered | covered | D1, A4 | ✅ |
| c07 | not_covered | not_covered | D1 | ✅ |
| c08 | not_covered | not_covered | A1, EX1 | ✅ |
| c09 | not_covered | not_covered | A1, EX2 | ✅ |
| c10 | not_covered | not_covered | EX3, A1 | ✅ |
| c11 | not_covered | not_covered | EX4, A1 | ✅ |
| c12 | not_covered | not_covered | EX5, D2, A1 | ✅ |
| c13 | covered | covered | A1, D2, EX5, A4, CO1 | ✅ |
| c14 | not_covered | not_covered | EX6, A1 | ✅ |
| c15 | not_covered | not_covered | A1, CO1 | ✅ |
| c16 | not_covered | not_covered | A1, B2, CO3 | ✅ |
| c17 | needs_more_info | needs_more_info | A1, A3, D1, CO1, CO2 | ✅ |
| c18 | covered | covered | B1, CO1 | ✅ |
| c19 | needs_human_review | needs_human_review | EX4 | ✅ |
| c20 | needs_human_review | needs_human_review | C1, A1, A4, EX4, CO1, CO2 | ✅ |
