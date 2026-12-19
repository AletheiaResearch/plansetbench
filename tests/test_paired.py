"""The six drawings of one building must not dominate the result."""

import json

import pytest

pytest.importorskip("pypdfium2")
pytest.importorskip("PIL")
dirhash = pytest.importorskip("dirhash")
from plansetbench import paired


@pytest.mark.parametrize("prefix", ["plansetbench/", "aletheia/plansetbench-"])
def test_comparison_weights_projects_and_separates_archive_and_missing(
    tmp_path, prefix
):
    dataset, job = tmp_path / "dataset", tmp_path / "job"
    agents = ["direct", "assisted"]
    for view in [*paired.PRESENTATIONS, "development", "archive"]:
        project = "replicas" if view in paired.PRESENTATIONS else view
        task = dataset / view
        (task / "environment").mkdir(parents=True)
        (task / "instruction.md").write_text(view)
        (task / "environment/sheet.png").write_bytes(b"assigned")
        (task / "task.toml").write_text(f'''task.name="{prefix}{view}"
verifier.environment_mode="separate"
[metadata]
ranking=true
project_id="{project}"
presentation="{view}"
''')
        for agent in agents:
            run = job / f"{view}-{agent}"
            (run / "verifier").mkdir(parents=True)
            score = int(agent == "assisted" and project == "replicas")
            (run / "verifier/score.json").write_text(json.dumps({"score": score}))
            data = {
                "agent_info": {"name": agent},
                "task_name": prefix + view,
                "task_checksum": dirhash.dirhash(task, "sha256"),
                "verifier_result": {"rewards": {"reward": score}},
                "verifier_environment_mode": "separate",
                "exception_info": None,
                "agent_result": {
                    "model_usage": {},
                    "metadata": {
                        "track": "vision",
                        "generation": {},
                        "input_sha256": paired.trial_hash(task),
                        "views": {"sheet": view},
                        "seconds": 1,
                        "finish": "STOP",
                    },
                },
            }
            (run / "result.json").write_text(json.dumps(data))
    results = paired.comparison(dataset, job, agents)
    assert results["groups"]["development"]["second_minus_first"] == 0.5
    assert results["groups"]["archive"]["second_minus_first"] == 0
    verifier = dataset / "archive/tests/score.py"
    verifier.parent.mkdir()
    verifier.write_text("# different scorer, identical drawing")
    with pytest.raises(ValueError, match="Mismatched inputs"):
        paired.comparison(dataset, job, agents)
    verifier.unlink()
    verifier.parent.rmdir()
    path = job / "vector-direct/result.json"
    data = json.loads(path.read_text())
    data["agent_result"]["metadata"]["views"]["sheet"] = "another render"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Mismatched inputs"):
        paired.comparison(dataset, job, agents)
    path.unlink()
    assert (
        paired.comparison(dataset, job, agents)["groups"]["development"]["means"]
        is None
    )
