## What was tested

Each cases.json row specifies ID, split, family, reference, scripted replies,
semantic verdict, contract verdict and expected provider calls. Both verdicts
were written by hand before running the metrics. The held split was reserved
until after development. It is published here and no longer blind.

* **Amount** uses [Inspect AI 0.3.298](https://inspect.aisi.org.uk/reference/inspect_ai.scorer.html)
  (MIT), match with numeric=True and location="exact" on a local TaskState.
  A single currency symbol is formatting. Two explicit currencies must agree
  under our semantic rule. Inspect removes currency marks, so $10 and €10
  match. The negative sign and decimal differences survived these probes.
* **Literal** uses [RapidFuzz 4.0.1](https://rapidfuzz.github.io/RapidFuzz/Usage/fuzz.html)
  (MIT), fuzz.ratio at 100 without preprocessing. Our labels treat Unicode
  canonical equivalents as equal and preserve punctuation. Raw code point
  comparison rejects the decomposed accents. **Absence** tests the wrapper
  before scoring. Blank or missing input abstains. Non-string input is
  unsupported. Those rows never invoke the underlying string metric.
* **JSON and retry** use [jsonschema 4.26.0](https://python-jsonschema.readthedocs.io/en/stable/validate/)
  (MIT), Draft202012Validator for one required integer answer and no extras.
  Python parsing and duplicate-key rejection precede validation. The wrapper
  abstains on invalid data and compares valid answers directly. A scripted
  iterator supplies up to two calls for retry rows. Only invalid data earns
  another attempt. A valid wrong answer ends the trial immediately. Calls
  include attempted reads from an exhausted provider. No live SDK is tested.

## Snapshot

| Split | Cases | False accepts / negatives | False rejects / positives | Abstained | Unsupported | Errors | Unexpected |
|---|---:|---:|---:|---:|---:|---:|---:|
| Dev | 14 | 1/9 | 1/5 | 3 | 0 | 0 | 0 |
| Held | 15 | 1/10 | 1/4 | 5 | 1 | 0 | 0 |

Negatives include expected abstentions. Any pass on a negative is a false
accept. Any fail or abstention on a positive is a false reject. Errors and
unsupported rows are excluded from both denominators. An incorrect abstention
versus rejection is still a contract mismatch if it violates the policy.
All four semantic disagreements were anticipated policy gaps. None suggests
an upstream defect. The small purposive sample cannot estimate field rates.
Use currency-aware comparison or NFC normalization when the task demands it.

## Signed currency

The [separate diagnostic](signed_currency/README.md) has six positive and
ten negative supported comparisons plus eight out-of-grammar answers.
Each generic scorer returned full credit on eight negatives and denied
full credit on three positives. Both accepted the grouped number $1,000
and rejected seven other unsupported inputs. The adapter abstained on
all eight. Unsupported decisions are outside the 16-case denominator.

The [raw scores](signed_currency/results.csv) retain partial F1 values.
Null expected decisions mean abstention. The first seven rows replay the
reported comparisons. Other cases include sign reversal, wrong currency,
precision and malformed inputs. This is a deliberately narrow grammar.
Results for unsupported formats reflect our policy, not a general standard.
The adapter and fixtures were developed together. There is no independent
holdout for this group. Treat CSV files as text in a parser.

## Verification

The original [summary](results/summary.csv) separates scorer decisions
from expected wrapper behavior. Zero unexpected outcomes means both
decisions and call counts matched the contract, even when semantic labels
disagreed. The replay checks each split against the archived rows, compares
the full original JSON except the Python version (historically 3.12.16),
and compares the original CSV files and both currency outputs byte for byte.

The release wrapper parses JSON fractions as Decimal and extends the integer
check to accept exact integral decimals without binary rounding. The CLI
default writes to dev-results to protect the archived snapshot. Neither
change alters the 29 frozen outcomes.
