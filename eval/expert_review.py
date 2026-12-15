"""Слепая разметка ответов FRAMES и согласие с оценкой модели."""
import argparse
import csv
import json
import random
from pathlib import Path

from eval.tasks import load_tasks


def compare(results, dataset, sheet):
    tasks = {t.id: t for t in load_tasks(dataset)}
    rows = [json.loads(line) for line in results.read_text("utf8").splitlines() if line.strip()]
    rows = [r for r in rows if r["source"] == "frames" and not r["error"]]
    random.Random(20261215).shuffle(rows)
    if not rows:
        raise ValueError("Для разметки нужны завершённые задачи FRAMES.")
    import hashlib
    items = {}
    for r in rows:
        key = hashlib.sha256(json.dumps([r["arch"], r["task_id"], r["answer"]], ensure_ascii=False).encode()).hexdigest()[:16]
        items[key] = r
    if not sheet.exists():
        with sheet.open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "question", "reference", "answer", "human_0_or_1"])
            for key, r in items.items():
                task = tasks[r["task_id"]]
                writer.writerow([key, task.question, task.answer, r["answer"], ""])
        return "Таблица создана. Эксперт вписывает 1 за верный ответ, 0 за неверный."
    with sheet.open(encoding="utf-8-sig", newline="") as f:
        labels = list(csv.DictReader(f))
    if {r["id"] for r in labels} != items.keys() or len(labels) != len(items):
        raise ValueError("Список ответов не совпал с исходным.")
    human = [int(r["human_0_or_1"]) for r in labels]
    if any(n not in (0, 1) for n in human):
        raise ValueError("Допустимы оценки 0 и 1.")
    judge = [int(items[r["id"]]["correct"]) for r in labels]
    n = len(labels)
    observed = sum(a == b for a, b in zip(human, judge)) / n
    h, j = sum(human)/n, sum(judge)/n
    chance = h*j + (1-h)*(1-j)
    kappa = round((observed-chance)/(1-chance), 3) if chance < 1 else None
    return f"Ответов {n}, совпадение {observed:.1%}, каппа Коэна {kappa}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("results", "dataset", "sheet"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    print(compare(args.results, args.dataset, args.sheet))

