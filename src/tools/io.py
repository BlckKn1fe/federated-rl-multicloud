from __future__ import annotations
import os, json, yaml, csv
from typing import Any, Dict
from mergedeep import merge

def load_yaml(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)
    if isinstance(data, dict) and 'inherit' in data:
        parent = load_yaml(data['inherit'])
        del data['inherit']
        data = merge(parent, data)
    return data

def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)

def save_json(path: str, obj: Any) -> None:
    ensure_dir(os.path.dirname(path))
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2)

def csv_writer(path: str, rows: list[dict]) -> None:
    ensure_dir(os.path.dirname(path))
    if not rows:
        return
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow(r)
