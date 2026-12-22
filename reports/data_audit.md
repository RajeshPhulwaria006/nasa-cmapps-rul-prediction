# FD001 Data Audit

- **Generated:** 2026-12-21 11:46:25 UTC
- **Scope:** FD001 train/test tables and official test RUL labels.
- **Parser:** whitespace-separated numeric values; Python standard library only.
- **Integrity note:** every status below is calculated from this run; expected counts are not substituted for observations.

## Check results

| Check | Status | Details |
|---|---|---|
| train_FD001.txt: 26-column shape | **PASS** | first-row width=26; malformed-width rows=0 |
| train_FD001.txt: numeric/finite data | **PASS** | non-finite values=0; parse/structure issues=0 |
| train_FD001.txt: duplicate rows | **PASS** | duplicates=0 |
| train_FD001.txt: cycle order | **PASS** | engines with decreasing cycles=0 |
| train_FD001.txt: unique engine-cycle pairs | **PASS** | engines with repeated cycles=0 |
| test_FD001.txt: 26-column shape | **PASS** | first-row width=26; malformed-width rows=0 |
| test_FD001.txt: numeric/finite data | **PASS** | non-finite values=0; parse/structure issues=0 |
| test_FD001.txt: duplicate rows | **PASS** | duplicates=0 |
| test_FD001.txt: cycle order | **PASS** | engines with decreasing cycles=0 |
| test_FD001.txt: unique engine-cycle pairs | **PASS** | engines with repeated cycles=0 |
| Training row count | **PASS** | observed=20631; expected=20631 |
| Training engine count | **PASS** | observed=100; expected=100 |
| Test row count | **PASS** | observed=13096; expected=13096 |
| Test engine count | **PASS** | observed=100; expected=100 |
| RUL label count | **PASS** | observed=100; expected=100 |
| RUL labels finite/valid | **PASS** | issues=0 |

## File summaries

### train_FD001.txt

- **Source:** src/data/train_FD001.txt
- **Rows:** 20631
- **Observed columns in first row:** 26
- **Distinct engine IDs:** 100
- **Duplicate full rows:** 0
- **Non-finite numeric values:** 0
- **Rows with unexpected width:** 0
- **Engines with decreasing cycle order:** 0
- **Engines with duplicate cycle values:** 0

### test_FD001.txt

- **Source:** src/data/test_FD001.txt
- **Rows:** 13096
- **Observed columns in first row:** 26
- **Distinct engine IDs:** 100
- **Duplicate full rows:** 0
- **Non-finite numeric values:** 0
- **Rows with unexpected width:** 0
- **Engines with decreasing cycle order:** 0
- **Engines with duplicate cycle values:** 0

#### Maximum observed cycle per test engine

| Engine ID | Maximum cycle |
|---:|---:|
| 1 | 31 |
| 2 | 49 |
| 3 | 126 |
| 4 | 106 |
| 5 | 98 |
| 6 | 105 |
| 7 | 160 |
| 8 | 166 |
| 9 | 55 |
| 10 | 192 |
| 11 | 83 |
| 12 | 217 |
| 13 | 195 |
| 14 | 46 |
| 15 | 76 |
| 16 | 113 |
| 17 | 165 |
| 18 | 133 |
| 19 | 135 |
| 20 | 184 |
| 21 | 148 |
| 22 | 39 |
| 23 | 130 |
| 24 | 186 |
| 25 | 48 |
| 26 | 76 |
| 27 | 140 |
| 28 | 158 |
| 29 | 171 |
| 30 | 143 |
| 31 | 196 |
| 32 | 145 |
| 33 | 50 |
| 34 | 203 |
| 35 | 198 |
| 36 | 126 |
| 37 | 121 |
| 38 | 125 |
| 39 | 37 |
| 40 | 133 |
| 41 | 123 |
| 42 | 156 |
| 43 | 172 |
| 44 | 54 |
| 45 | 152 |
| 46 | 146 |
| 47 | 73 |
| 48 | 78 |
| 49 | 303 |
| 50 | 74 |
| 51 | 144 |
| 52 | 189 |
| 53 | 164 |
| 54 | 121 |
| 55 | 113 |
| 56 | 136 |
| 57 | 160 |
| 58 | 176 |
| 59 | 94 |
| 60 | 147 |
| 61 | 159 |
| 62 | 232 |
| 63 | 155 |
| 64 | 168 |
| 65 | 71 |
| 66 | 147 |
| 67 | 71 |
| 68 | 187 |
| 69 | 54 |
| 70 | 152 |
| 71 | 68 |
| 72 | 131 |
| 73 | 112 |
| 74 | 137 |
| 75 | 88 |
| 76 | 205 |
| 77 | 162 |
| 78 | 72 |
| 79 | 101 |
| 80 | 133 |
| 81 | 213 |
| 82 | 162 |
| 83 | 73 |
| 84 | 172 |
| 85 | 34 |
| 86 | 110 |
| 87 | 56 |
| 88 | 68 |
| 89 | 177 |
| 90 | 146 |
| 91 | 234 |
| 92 | 150 |
| 93 | 244 |
| 94 | 133 |
| 95 | 89 |
| 96 | 97 |
| 97 | 134 |
| 98 | 121 |
| 99 | 97 |
| 100 | 198 |

## Official RUL labels

- **Source:** src/data/RUL_FD001.txt
- **Parsed labels:** 100
- **Finite labels:** 100
- **Parsing/quality issues:** 0
- **Minimum label:** 7
- **Maximum label:** 145

## Interpretation notes

- Each row is an observation within an engine trajectory; rows from one engine are not independent.
- Each official test RUL value corresponds to a test engine's final observed cycle. Confirm file/engine ordering before joining labels to engine IDs.
- Expected benchmark counts are validation targets, not hard-coded observed results.
- A passing audit covers only the checks listed here; it does not guarantee suitability for every modeling task.
