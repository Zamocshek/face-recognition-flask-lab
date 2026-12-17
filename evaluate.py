"""Відтворення навчального експерименту через Flask test_client."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from app import create_app

ROOT = Path(__file__).resolve().parent


def submit(client, endpoint, path, name=None):
    with path.open("rb") as stream:
        form = {"image": (stream, path.name)}
        if name is not None:
            form["name"] = name
        response = client.post(endpoint, data=form)
    return response.status_code, response.get_json() or {}


def run(manifest):
    definition = json.loads(manifest.read_text(encoding="utf-8-sig"))
    folder = manifest.parent
    rows = []
    # Chroma на Windows може утримувати файли HNSW до завершення процесу.
    with TemporaryDirectory(prefix="face-lab-eval-", ignore_cleanup_errors=True) as storage:
        client = create_app(storage).test_client()
        assert client.get("/").status_code == 200
        for row in definition["enroll"]:
            code, result = submit(client, "/", folder / row["image"], row["name"])
            if code != 200:
                raise RuntimeError(f"Додавання {row['name']} завершилося помилкою: {result}")
            print(f"Додано: {row['name']} | HTTP {code} | зразків: {result['count']}")
        for probe in definition["test"]:
            code, result = submit(client, "/recognize", folder / probe["image"])
            expected = probe["name"]
            prediction = result.get("name")
            ok = code == (400 if probe["kind"] == "invalid" else 200) and prediction == expected
            rows.append({
                **probe, "prediction": prediction, "http": code, "confidence": result.get("confidence"),
                "distance": result.get("distance"), "correct": ok,
            })
            print(f"{probe['kind']}: {expected or '—'} → {prediction or result.get('message', '—')} "
                  f"| HTTP {code} | оцінка {result.get('confidence', '—')}")
    totals = {}
    for kind in dict.fromkeys(row["kind"] for row in rows):
        selected = [row for row in rows if row["kind"] == kind]
        totals[kind] = {"correct": sum(row["correct"] for row in selected), "total": len(selected)}
    print(json.dumps(totals, ensure_ascii=False))
    return {"enrolled": definition["enroll"], "cases": rows, "metrics": totals}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "demo.json")
    parser.add_argument("--output", type=Path, default=ROOT / "demo-results.json")
    args = parser.parse_args()
    args.output.write_text(json.dumps(run(args.manifest), ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
