"""Local JSON storage for pricing scenarios."""

import json
import os
import time
from pathlib import Path

DEFAULT_DIR = Path.home() / ".kdp-cli"


def storage_dir():
    env = os.environ.get("KDP_DATA_DIR")
    return Path(env) if env else DEFAULT_DIR


def scenario_path():
    return storage_dir() / "scenarios.json"


def load_scenarios():
    path = scenario_path()
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    return data if isinstance(data, list) else []


def save_scenarios(scenarios):
    path = scenario_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(scenarios, fh, indent=2)


def add_scenario(name, kind, inputs, result):
    scenarios = load_scenarios()
    scenarios.append(
        {
            "name": name,
            "kind": kind,
            "inputs": inputs,
            "result": result,
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
    )
    save_scenarios(scenarios)
    return scenarios[-1]


def find_scenario(name):
    for scenario in load_scenarios():
        if scenario.get("name") == name:
            return scenario
    return None
