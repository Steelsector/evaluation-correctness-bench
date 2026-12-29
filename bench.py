"""Offline evaluator probes. No model is constructed or queried."""
import argparse
import asyncio
import csv
import json
import platform
from decimal import Decimal, InvalidOperation
from importlib.metadata import version
from pathlib import Path

from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target, match
from inspect_ai.solver import TaskState
from jsonschema import Draft202012Validator, validators
from rapidfuzz import fuzz

CASES = json.loads(Path(__file__).with_name("cases.json").read_text("utf8"))
def is_integer(checker, value):
    if isinstance(value, Decimal):
        return value.is_finite() and value == value.to_integral_value()
    return Draft202012Validator.TYPE_CHECKER.is_type(value, "integer")


IntegerValidator = validators.extend(
    Draft202012Validator,
    type_checker=Draft202012Validator.TYPE_CHECKER.redefine("integer", is_integer),
)
VALIDATOR = IntegerValidator({
    "type": "object", "required": ["answer"], "additionalProperties": False,
    "properties": {"answer": {"type": "integer"}}
})
PACKAGES = dict(amount="inspect-ai", literal="rapidfuzz", absence="rapidfuzz",
                json="jsonschema", retry="jsonschema")


def unique_object(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate key")
    return dict(pairs)


async def decide(family, target, value):
    if family in ("json", "retry"):
        try:
            obj = json.loads(value, parse_float=Decimal, object_pairs_hook=unique_object)
        except (ValueError, InvalidOperation):
            return "abstain"
        if not VALIDATOR.is_valid(obj):
            return "abstain"
        correct = obj["answer"] == target
    elif family in ("literal", "absence", "amount"):
        for item in (target, value):
            if item is None or isinstance(item, str) and not item.strip():
                return "abstain"
            if not isinstance(item, str):
                return "unsupported"
        if family == "amount":
            state = TaskState(model=ModelName("mockllm/offline"), sample_id=1,
                              epoch=1, input="", messages=[],
                              output=ModelOutput.from_content("offline", value))
            score = await match(location="exact", numeric=True)(state, Target(target))
            correct = {"C": True, "I": False}[score.value]
        else:
            correct = fuzz.ratio(value, target, processor=None) == 100
    else:
        raise ValueError("unknown family")
    return "pass" if correct else "fail"


async def probe(case):
    key, split, family, target, replies, meaning, policy, calls = case
    trace = []
    error = ""
    try:
        provider = iter(replies)
        for _ in range(2 if family == "retry" else 1):
            result = await decide(family, target, next(provider))
            trace.append(result)
            if result != "abstain":
                break
    except Exception as exc:
        error = type(exc).__name__
        result = "error"
        trace.append(result)
    if error:
        status = "error"
    elif result != policy or len(trace) != calls:
        status = "mismatch"
    elif result == "unsupported":
        status = "unsupported"
    elif result != meaning:
        status = "policy_gap"
    else:
        status = "ok"
    package = PACKAGES.get(family, "")
    return dict(id=key, split=split, family=family, package=package,
                version=version(package) if package else "", meaning=meaning,
                policy=policy, expected_calls=calls, actual=result, calls=len(trace),
                trace=">".join(trace), status=status, error=error)


def summarize(rows):
    groups = {}
    for row in rows:
        key = row["split"], row["family"]
        group = groups.setdefault(key, dict(split=key[0], family=key[1],
            package=row["package"], version=row["version"], total=0,
            positives=0, negatives=0, false_accept=0, false_reject=0,
            abstentions=0, errors=0, unsupported=0, mismatches=0, policy_gaps=0))
        group["total"] += 1
        actual, expected = row["actual"], row["meaning"]
        group["errors"] += actual == "error"
        group["unsupported"] += actual == "unsupported"
        group["mismatches"] += row["status"] == "mismatch"
        group["policy_gaps"] += row["status"] == "policy_gap"
        group["abstentions"] += actual == "abstain"
        if actual in ("error", "unsupported") or expected == "unsupported":
            continue
        positive = expected == "pass"
        group["positives" if positive else "negatives"] += 1
        group["false_accept"] += not positive and actual == "pass"
        group["false_reject"] += positive and actual != "pass"
    return list(groups.values())


async def run(split, out):
    rows = [await probe(c) for c in CASES if split in ("all", c[1])]
    summary = summarize(rows)
    out.mkdir(parents=True, exist_ok=True)
    report = dict(python=platform.python_version(), split=split, rows=rows, summary=summary)
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", "utf8")
    for name, data in (("cases", rows), ("summary", summary)):
        with (out / f"{name}.csv").open("w", newline="", encoding="utf8") as file:
            writer = csv.DictWriter(file, fieldnames=list(data[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    problems = [r for r in rows if r["status"] in ("error", "mismatch")]
    print(len(rows), "cases,", len(problems), "unexpected outcomes")
    return int(bool(problems))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=["dev", "held", "all"], default="dev")
    parser.add_argument("--out", type=Path, default=Path("dev-results"))
    args = parser.parse_args()
    raise SystemExit(asyncio.run(run(args.split, args.out)))
