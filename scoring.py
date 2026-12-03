from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import TextIO


class ScoreError(ValueError):
    pass


@dataclass(frozen=True)
class Score:
    entry_id: str
    title: str
    judge_id: str
    value: Decimal


@dataclass(frozen=True)
class Result:
    rank: int
    entry_id: str
    title: str
    judge_count: int
    total: Decimal
    average: Decimal


def read_scores(source: TextIO) -> list[Score]:
    required = ("entry_id", "title", "judge_id", "score")
    reader = csv.reader(source, strict=True)

    try:
        header = next(reader, None)

        if header is None or tuple(header) != required:
            raise ScoreError(
                "CSV header must be: entry_id,title,judge_id,score"
            )

        scores = []

        for row in reader:
            if not row or all(not cell.strip() for cell in row):
                continue

            if len(row) != len(required):
                raise ScoreError(
                    f"CSV line {reader.line_num}: expected 4 fields"
                )

            entry_id, title, judge_id, raw_score = (
                cell.strip() for cell in row
            )

            try:
                value = Decimal(raw_score)
            except InvalidOperation as error:
                raise ScoreError(
                    f"CSV line {reader.line_num}: score must be numeric"
                ) from error

            scores.append(Score(entry_id, title, judge_id, value))

    except csv.Error as error:
        raise ScoreError(
            f"Invalid CSV near line {reader.line_num}: {error}"
        ) from error

    return scores


def rank_entries(scores: list[Score]) -> list[Result]:
    if not scores:
        raise ScoreError("At least one score is required")

    entries: dict[str, tuple[str, dict[str, Decimal]]] = {}

    for score in scores:
        if not all((
            score.entry_id.strip(),
            score.title.strip(),
            score.judge_id.strip(),
        )):
            raise ScoreError(
                "Entry ID, title and judge ID must not be blank"
            )

        if (
            not score.value.is_finite()
            or not Decimal("0") <= score.value <= Decimal("10")
        ):
            raise ScoreError(
                f"Entry {score.entry_id}: score must be between 0 and 10"
            )

        if score.value != score.value.quantize(Decimal("0.01")):
            raise ScoreError(
                f"Entry {score.entry_id}: use at most two decimal places"
            )

        title, by_judge = entries.setdefault(
            score.entry_id, (score.title, {})
        )

        if score.title != title:
            raise ScoreError(
                f"Entry {score.entry_id}: inconsistent titles"
            )

        if score.judge_id in by_judge:
            raise ScoreError(
                f"Entry {score.entry_id}: duplicate score "
                f"from {score.judge_id}"
            )

        by_judge[score.judge_id] = score.value

    expected_panel = set(next(iter(entries.values()))[1])

    for entry_id, (_, by_judge) in entries.items():
        if set(by_judge) != expected_panel:
            raise ScoreError(
                f"Entry {entry_id}: every entry must have "
                "the same judge panel"
            )

    ordered = sorted(
        (
            (
                entry_id,
                title,
                len(by_judge),
                sum(by_judge.values(), Decimal("0")),
            )
            for entry_id, (title, by_judge) in entries.items()
        ),
        key=lambda entry: (-entry[3], entry[0]),
    )

    results = []
    previous_total = None
    rank = 0

    for position, entry in enumerate(ordered, start=1):
        entry_id, title, count, total = entry

        if total != previous_total:
            rank = position

        results.append(
            Result(
                rank=rank,
                entry_id=entry_id,
                title=title,
                judge_count=count,
                total=total,
                average=total / count,
            )
        )

        previous_total = total

    return results


def write_results(
    results: list[Result],
    destination: TextIO,
) -> None:
    writer = csv.writer(destination, lineterminator="\n")

    writer.writerow((
        "rank",
        "entry_id",
        "title",
        "judge_count",
        "total",
        "average",
    ))

    for result in results:
        average = result.average.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        writer.writerow((
            result.rank,
            result.entry_id,
            result.title,
            result.judge_count,
            f"{result.total:.2f}",
            str(average),
        ))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)

    args = parser.parse_args(argv)

    try:
        with args.input.open(
            encoding="utf-8-sig",
            newline="",
        ) as source:
            results = rank_entries(read_scores(source))

        if args.output:
            with args.output.open(
                "x",
                encoding="utf-8",
                newline="",
            ) as destination:
                write_results(results, destination)

            print(
                f"Ranked {len(results)} entries. "
                f"Results: {args.output}"
            )
        else:
            write_results(results, sys.stdout)

    except (OSError, UnicodeError, ScoreError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
