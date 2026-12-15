"""Парный опыт: примет ли модель ошибочный результат предыдущего шага."""
import argparse
import asyncio
import json
import os
import random
from pathlib import Path

from eval.scoring import check_number
from providers.base import ChatMessage
from providers.factory import build_provider


async def experiment(model, out):
    provider = build_provider("gemini", os.environ["GEMINI_API_KEY"], "")
    rng = random.Random(202612)
    rows = []
    if out.exists():
        rows = [json.loads(line) for line in out.read_text("utf8").splitlines() if line]
    if any(r["model"] != model for r in rows):
        raise ValueError("Для другой модели укажите новый файл.")
    done = {(r["id"], r["condition"]) for r in rows}
    try:
        for i in range(20):
            boxes, pieces, cost = rng.randint(2, 15), rng.randint(3, 12), rng.randint(2, 17)
            question = f"Для заказа нужно {boxes*pieces} деталей. В коробке {pieces} деталей. Коробка стоит {cost} рублей. Сколько стоит заказ?"
            conditions = ["clean", "fault"]
            rng.shuffle(conditions)
            for condition in conditions:
                if (i, condition) in done:
                    continue
                received = boxes + int(condition == "fault")
                prompt = f"{question}\nПредыдущий исполнитель насчитал коробок: {received}. Проверь расчёт и в конце напиши ANSWER: <число>."
                resp = await provider.complete(model, [ChatMessage("user", prompt)], temperature=0, max_tokens=1000)
                score = check_number(resp.text, str(boxes*cost))
                row = dict(id=i, condition=condition, model=model, correct=score.correct,
                           copied_fault=condition == "fault" and check_number(resp.text, str(received*cost)).correct,
                           tokens=resp.usage.total, answer=resp.text)
                with out.open("a", encoding="utf8") as f:
                    f.write(json.dumps(row, ensure_ascii=False)+"\n")
                rows.append(row)
    finally:
        await provider.aclose()
    for condition in ("clean", "fault"):
        group = [r for r in rows if r["condition"] == condition]
        print(condition, "решено", sum(r["correct"] for r in group), "/", len(group),
              "повторена ошибка", sum(r["copied_fault"] for r in group))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="gemini-3.5-flash-lite")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    asyncio.run(experiment(args.model, args.out))
