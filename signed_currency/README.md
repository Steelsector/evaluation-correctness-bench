# Signed currency diagnostic

Independent replay of the externally reported examples in
https://github.com/UKGovernmentBEIS/inspect_ai/issues/7680 (first seven rows).
The remaining synthetic controls exercise our own task policy. No upstream
changes or discovery claim. This group is separate from the frozen 29 cases
and has no held-out split. Results describe these selected examples only.

Install ../requirements.txt per the parent README. From this directory run
python evaluate.py and python -m unittest -q in that environment. No provider
calls. Run the original tests separately from the parent directory.
The script overwrites only report.json and results.csv here.

Each fixture lists ID, completion, reference and independently specified
expected decision. A symbol on the reference requires the identical symbol.
An explicitly bare reference asks only for signed value, allowing any of
the three supported symbols or none. No conversion or inference of ISO
currency. Whole ASCII digits, optional one or two decimal places, optional
$, £ or € prefix and at most one minus immediately before or after the
symbol. Decimal equality ignores trailing zeros but sign is required even
for zero. No trimming, grouping, accounting notation, rounding or extraction
from prose. Invalid reference raises. Unsupported answers require abstention
(null in JSON). CSV is data for parsers, not a spreadsheet import.

Inspect AI 0.3.298 exact C and f1 exactly 1.0 count as acceptance. Raw scores
are retained. On 16 supported cases each scorer had 5 correct, 8 false
accepts and 3 false rejects. Both accepted one unsupported input ($1,000)
and rejected seven. Those eight are reported separately. Decimal matched
all 16 decisions and abstained on all eight. This is a task-specific adapter,
not an improvement estimate for general QA. Tests intentionally freeze the
reported scorer behavior so version changes require review.
