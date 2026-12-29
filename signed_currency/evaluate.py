import asyncio
import csv
import json
import re
from decimal import Decimal
from importlib.metadata import version
from pathlib import Path

from inspect_ai.model import ModelName, ModelOutput
from inspect_ai.scorer import Target, exact, f1
from inspect_ai.solver import TaskState

ROOT = Path(__file__).parent
MONEY = re.compile(r"(-?)([$£€]?)(-?)([0-9]+(?:\.[0-9]{1,2})?)")


def parse(text):
    m = MONEY.fullmatch(text)
    if not m:
        return None
    left, currency, right, value = m.groups()
    if left and right:
        return None
    return currency, Decimal((left or right) + value)


def compare(answer, target):
    a, t = parse(answer), parse(target)
    if not t:
        raise ValueError("Invalid reference")
    if not a:
        return None
    return (
        (not t[0] or a[0] == t[0])
        and a[1] == t[1]
        and a[1].is_signed() == t[1].is_signed()
    )


def outcome(expected, decision):
    if expected is None:
        return (
            "abstain"
            if decision is None
            else "unsupported_accept"
            if decision
            else "unsupported_reject"
        )
    if decision is None:
        return "unexpected_abstention"
    if decision == expected:
        return "correct"
    return "false_accept" if decision else "false_reject"


async def evaluate():
    rows = []
    scorers = {"exact": exact(), "f1": f1()}
    for i, (name, answer, target, expected) in enumerate(
        json.loads((ROOT / "cases.json").read_text(encoding="utf8")), 1
    ):
        state = TaskState(
            model=ModelName("mockllm/offline"),
            sample_id=i,
            epoch=1,
            input="",
            messages=[],
            output=ModelOutput.from_content("offline", answer),
        )
        row = {
            "case": name,
            "answer": answer,
            "target": target,
            "mode": "currency" if parse(target)[0] else "bare",
            "expected": expected,
        }
        for key, scorer in scorers.items():
            value = (await scorer(state, Target(target))).value
            decision = (
                {"C": True, "I": False}[value] if key == "exact" else value == 1.0
            )
            row[key] = value
            row[key + "_result"] = outcome(expected, decision)
        row["decimal"] = compare(answer, target)
        row["decimal_result"] = outcome(expected, row["decimal"])
        rows.append(row)
    return rows


if __name__ == "__main__":
    from collections import Counter

    rows = asyncio.run(evaluate())
    summary = {
        k: dict(Counter(r[k + "_result"] for r in rows))
        for k in ("exact", "f1", "decimal")
    }
    report = {"inspect_ai": version("inspect-ai"), "summary": summary, "rows": rows}
    print(report["inspect_ai"], summary)
    (ROOT / "report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
    with (ROOT / "results.csv").open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        for row in rows:
            w.writerow({k: "abstain" if v is None else v for k, v in row.items()})
    if any(r["decimal"] is not r["expected"] for r in rows):
        raise SystemExit(1)
