"""Read a completed two-system Harbor job. Count each building once."""

import argparse
import json
import tomllib
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from dirhash import dirhash

from .allowance import trial_hash
from .export import PRESENTATIONS


def comparison(dataset, job, agents):
    first, second = agents
    if first == second:
        raise ValueError("Choose two distinct systems")
    groups = defaultdict(lambda: defaultdict(dict))
    expected = {}
    for config in sorted(dataset.glob("*/task.toml")):
        task = tomllib.loads(config.read_text())
        meta, name = task["metadata"], task["task"]["name"]
        view = meta["presentation"]
        if not meta["ranking"] or name in expected:
            raise ValueError(f"Unranked or repeated task: {name}")
        family = "development" if view in PRESENTATIONS else view
        views = groups[family][meta["project_id"]]
        if view in views:
            raise ValueError(f"Repeated presentation: {name}")
        views[view] = name
        # Harbor 0.30 hashes the full task, including the separate verifier and answers.
        expected[name] = trial_hash(config.parent), dirhash(config.parent, "sha256")
    if not expected:
        raise ValueError("No tasks")

    results = {agent: {} for agent in agents}
    versions, images = {}, {}
    for path in sorted(job.glob("*/result.json")):
        trial = json.loads(path.read_text())
        info = trial["agent_info"]
        agent, name = info["name"], trial["task_name"]
        if agent not in results or name not in expected or name in results[agent]:
            raise ValueError(f"Unexpected or repeated trial: {agent}/{name}")
        if trial["exception_info"]:
            results[agent][name] = {
                "failure": trial["exception_info"]["exception_type"]
            }
            continue
        context = trial["agent_result"]
        meta = context["metadata"]
        if meta["track"] not in ("vision", "pipeline", "agent"):
            raise ValueError("Controls do not measure solver performance")
        settings = {
            "agent": info,
            "track": meta["track"],
            "generation": meta["generation"],
            "recipe": meta.get("recipe"),
            "trace_settings": meta.get("trace_settings"),
        }
        if versions.setdefault(agent, settings) != settings:
            raise ValueError(f"Mixed system settings: {agent}")
        if (
            trial["verifier_environment_mode"] != "separate"
            or (meta["input_sha256"], trial["task_checksum"]) != expected[name]
            or images.setdefault(name, meta["views"]) != meta["views"]
        ):
            raise ValueError(f"Mismatched inputs or verifier for {name}")
        score = json.loads((path.parent / "verifier/score.json").read_text())
        if score["score"] != trial["verifier_result"]["rewards"]["reward"]:
            raise ValueError(f"Inconsistent verifier reward for {name}")
        results[agent][name] = {
            **score,
            "task_checksum": trial["task_checksum"],
            "finish": meta["finish"],
            "seconds": meta["seconds"],
            "usage": context["model_usage"],
            "vertex_list_usd": meta.get("vertex_list_usd"),
            "serving_calls": meta.get("serving_calls"),
            "model_version": meta.get("model_version"),
        }

    summaries = {}
    for family, projects in groups.items():
        scores = {}
        missing = []
        for project, views in projects.items():
            if (
                views.keys() & PRESENTATIONS.keys()
                and views.keys() != PRESENTATIONS.keys()
            ):
                missing.append(f"{project}: incomplete format set")
                continue
            pair = {}
            for agent in agents:
                values = []
                for name in views.values():
                    result = results[agent].get(name)
                    if result is None or "failure" in result:
                        missing.append(f"{agent}: {name}")
                    else:
                        values.append(result["score"])
                if len(values) == len(views):
                    pair[agent] = fmean(values)
            scores[project] = pair
        means = (
            None
            if missing
            else {
                agent: fmean(pair[agent] for pair in scores.values())
                for agent in agents
            }
        )
        summaries[family] = {
            "missing_or_failed": missing,
            "means": means,
            "projects": scores,
            "second_minus_first": None if missing else means[second] - means[first],
        }
    return {"systems": versions, "groups": summaries, "trials": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("job", type=Path)
    parser.add_argument("agents", nargs=2)
    args = parser.parse_args()
    print(json.dumps(comparison(args.dataset, args.job, args.agents), indent=2))
