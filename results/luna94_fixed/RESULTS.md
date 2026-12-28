# Game of 24 · GPT-6 Luna

We tested ranks 906–999 three times each. The six methods used the same 94 puzzles. Each pass was a separate run without a fixed model seed. We excluded all development trials.

| Method | Pass 1 | Pass 2 | Pass 3 | Solved / 282 | Success | SD (pp) | Calls | Est. USD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Zero-shot IO | 69 | 72 | 76 | 217 | 76.95% | 3.74 | 282 | 0.0679 |
| Five-shot IO | 68 | 66 | 74 | 208 | 73.76% | 4.43 | 282 | 0.0692 |
| Five-shot CoT | 62 | 70 | 67 | 199 | 70.57% | 4.30 | 282 | 0.1054 |
| ToT (b = 1) | 50 | 67 | 47 | 164 | 58.16% | 11.47 | 3611 | 0.3804 |
| ToT (b = 5) | 61 | 58 | 64 | 183 | 64.89% | 3.19 | 11375 | 0.7937 |
| Hybrid ToT (b = 5) | 55 | 55 | 60 | 170 | 60.28% | 3.07 | 4497 | 0.4019 |

Pass columns count correct solutions out of 94. SD is the sample standard deviation of pass success rates in percentage points. A missing answer counts as a failure. Costs use standard uncached token prices.

## Answer availability for direct prompting and CoT

| Method | Returned answer | Completion | Correct among returned answers |
|---|---:|---:|---:|
| Zero-shot IO | 236/282 | 83.69% | 217/236 (91.95%) |
| Five-shot IO | 233/282 | 82.62% | 208/233 (89.27%) |
| Five-shot CoT | 204/282 | 72.34% | 199/204 (97.55%) |

These conditional percentages exclude missing answers and may favour methods that complete only easier puzzles. The main comparison includes every trial. Search methods return an expression only after validation, so their return rates are not comparable to direct prompting.

Each request allowed 1,024 output tokens. Move proposals used reasoning effort none. The other calls used the default setting. Search requested up to five moves toward 24. The hybrid method scored two-number states using exact arithmetic. Differences may reflect both search and reasoning settings.
