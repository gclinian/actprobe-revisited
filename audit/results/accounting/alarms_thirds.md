Table B3 (lead's computation): false-alarm rate on successes / detection rate on failures at the global conformal
threshold (alpha = 0.15), seen tasks, by thirds of tasks sorted by failure rate.
Rule: n tasks sorted by failure rate; the floor(n/3) easiest and floor(n/3) hardest positions form the outer thirds,
the rest the middle; tasks with exactly equal failure rate share the positions they occupy equally (fractional
weights), so the result does not depend on the order of ties. Rates = sum of alarms / sum of episodes over folds
and seeds. Input: results/audit_CV/alarms_task.csv. Output: results/accounting/alarms_thirds.md

| Setting | Detector | Easy third | Middle third | Hard third | tasks (outer third size) |
|---|---|---|---|---|---|
| pi0 | ActProbe (full) | 1.6 / 0.0 | 12.8 / 27.3 | 48.4 / 76.7 | 10 (3) |
| pi0 | ActProbe, action features only | 4.3 / 0.0 | 21.8 / 47.0 | 8.3 / 56.2 | 10 (3) |
| pi0 | STAC-Single | 13.0 / 0.0 | 12.8 / 43.2 | 12.5 / 18.6 | 10 (3) |
| pi0 | Task prior | 0.0 / 0.0 | 0.0 / 0.0 | 100.0 / 100.0 | 10 (3) |
| OpenVLA | ActProbe (full) | 2.6 / 21.2 | 14.4 / 42.9 | 45.5 / 55.4 | 10 (3) |
| OpenVLA | ActProbe, action features only | 2.0 / 24.2 | 21.0 / 56.0 | 13.3 / 29.5 | 10 (3) |
| OpenVLA | STAC-Single | 6.0 / 15.2 | 16.4 / 28.6 | 7.3 / 18.9 | 10 (3) |
| OpenVLA | Task prior | 0.0 / 0.0 | 0.0 / 0.0 | 100.0 / 100.0 | 10 (3) |
| GR00T | ActProbe (full) | 0.7 / 8.3 | 13.0 / 45.4 | 61.2 / 81.8 | 22 (7) |
| GR00T | ActProbe, action features only | 4.9 / 24.1 | 21.8 / 56.8 | 29.9 / 51.2 | 22 (7) |
| GR00T | STAC-Single | 6.2 / 30.6 | 22.4 / 53.0 | 18.8 / 36.7 | 22 (7) |
| GR00T | Task prior | 0.0 / 0.0 | 0.0 / 0.0 | 100.0 / 100.0 | 22 (7) |
| pi0.5-S | ActProbe (full) | 2.0 / 6.9 | 10.8 / 25.8 | 39.7 / 69.2 | 24 (8) |
| pi0.5-S | ActProbe, action features only | 7.1 / 12.7 | 17.0 / 32.6 | 26.2 / 54.1 | 24 (8) |
| pi0.5-S | STAC-Single | 9.5 / 23.5 | 17.6 / 34.4 | 14.6 / 43.6 | 24 (8) |
| pi0.5-S | Task prior | 0.0 / 0.0 | 0.0 / 0.0 | 89.5 / 91.0 | 24 (8) |
| pi0.5-L | ActProbe (full) | 1.9 / 16.7 | 8.7 / 28.8 | 100.0 / 92.7 | 5 (1) |
| pi0.5-L | ActProbe, action features only | 5.6 / 45.2 | 13.4 / 31.5 | 59.3 / 93.5 | 5 (1) |
| pi0.5-L | STAC-Single | 5.6 / 42.9 | 11.7 / 37.0 | 0.0 / 80.5 | 5 (1) |
| pi0.5-L | Task prior | 0.0 / 0.0 | 0.0 / 0.0 | 100.0 / 100.0 | 5 (1) |
