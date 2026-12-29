# Evaluation correctness bench

Can a scorer give full credit for an answer with the wrong sign?
On Inspect AI 0.3.298, both exact and F1 accepted `-$35` for `$35`.
This offline Python benchmark tests how scoring rules handle synthetic
answers, including missing values, Unicode, JSON validation and retries.

**Original benchmark** · 14 development and 15 held-out cases. Each split
had one false acceptance and one false rejection under the task rules.
All four disagreements were expected. The published holdout is now visible.

**Signed currency** · Separate diagnostic with no holdout.

| Scorer | Correct / 16 | False accepts | False rejects | Abstained / 8 unsupported |
|---|---:|---:|---:|---:|
| Inspect exact | 5 | 8 | 3 | 0 |
| Inspect F1 at full credit | 5 | 8 | 3 | 0 |
| Task-specific Decimal comparison | 16 | 0 | 0 | 8 |

These selected examples measure scoring behavior. They cannot estimate
model quality, real-world error rates or performance on unseen currencies.
See [methodology and results](METHODOLOGY.md) and the [currency rules](signed_currency/README.md).

## Reproduce

On Linux with Python 3.12, run from the repository root.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python verify.py
```

Installation and CI advisory checks need network access. The replay runs
15 tests (13 original and two release regressions) and both benchmark entry points offline in one command. It uses
temporary outputs and exits nonzero on drift. No model, keys or API calls
are needed. For an individual split run
`.venv/bin/python bench.py --split held --out held-results`.

## Credit and licensing

[edmund-ml reported the sign behavior in Inspect AI #7680](https://github.com/UKGovernmentBEIS/inspect_ai/issues/7680).
The first seven currency cases independently exercise those public numeric
examples. This project provides a local comparator and makes no upstream fix.

The [MIT license](LICENSE) covers Steelsector’s original code, documentation,
synthetic fixtures and generated results to the extent copyright applies.
Development used OpenAI Codex assistance. No upstream source, datasets or
dependency distributions are bundled. Public observations remain credited
to their source. Inspect AI, RapidFuzz and jsonschema are MIT licensed.
Dependencies retain their respective licenses.
