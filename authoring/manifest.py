"""Freeze a fresh ranked Harbor export, including its isolated verifiers."""

import csv
import sys
import tomllib
from pathlib import Path

from dirhash import dirhash

from plansetbench.allowance import trial_hash


def write_manifest(dataset, output):
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(
        [
            "version",
            "task_name",
            "project_id",
            "presentation",
            "category",
            "input_sha256",
            "task_checksum",
        ]
    )
    for path in sorted(dataset.glob("*/task.toml")):
        spec = tomllib.loads(path.read_text())
        task, meta = spec["task"], spec["metadata"]
        if not meta["ranking"]:
            raise ValueError(f"Unranked task: {path}")
        writer.writerow(
            [
                task["version"],
                task["name"],
                meta["project_id"],
                meta["presentation"],
                meta["category"],
                trial_hash(path.parent),
                dirhash(path.parent, "sha256"),
            ]
        )


if __name__ == "__main__":
    write_manifest(Path(sys.argv[1]), sys.stdout)
