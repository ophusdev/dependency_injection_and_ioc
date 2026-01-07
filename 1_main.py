#!/usr/bin/env python

import csv
import json
from pathlib import Path
from typing import Any


def read_csv(path: str) -> list[dict[str, Any]]:
    with Path.open(path) as file:
        reader = csv.reader(file, delimiter=";")

        next(reader, None)

        return [
            {
                "id": int(r[0]),
                "city": r[1],
                "continent": r[2],
            }
            for r in reader
        ]


def transform(data: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [d for d in data if d["continent"] == "Europe"]


def export(data: list[dict[str, Any]]) -> None:
    with Path.open("output/1_export.json", "w") as file:
        file.write(json.dumps(data, indent=4))


if __name__ == "__main__":
    data = read_csv("_samples/data.csv")
    data = transform(data)
    export(data)
