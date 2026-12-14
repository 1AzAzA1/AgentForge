import { useState } from "react";
import { Card } from "../ui/Card";

type Stats = { n: number; correct: number; tokens_per_task: number; seconds_per_task: number };

function readStats(value: Stats): Stats {
  if (!value || ![value.n, value.correct, value.tokens_per_task, value.seconds_per_task]
    .every(n => Number.isFinite(n) && n >= 0) || value.correct > value.n) {
    throw new Error("В файле отсутствуют показатели запуска.");
  }
  return value;
}

export function RunComparison() {
  const [values, setValues] = useState<Stats[]>([]);
  const [error, setError] = useState("");
  return <Card><details><summary>Сравнить одного агента и команду</summary>
    <label>Отчёт замера (summary.json) <input type="file" accept=".json" onChange={async e => {
      const file = e.target.files?.[0];
      if (!file) return;
      try {
        const data = JSON.parse(await file.text()).architectures;
        setValues([readStats(data.single), readStats(data.team)]);
        setError("");
      } catch {
        setValues([]);
        setError("Нужен summary.json с результатами обоих режимов.");
      }
    }} /></label>
    {error && <p role="alert">{error}</p>}
    {!!values.length && <table><thead><tr><th>Режим</th><th>Решено</th><th>Токенов на задачу</th><th>Секунд на задачу</th></tr></thead>
      <tbody>{values.map((v,i) => <tr key={i}><td>{i ? "Команда" : "Один агент"}</td>
        <td>{v.correct} / {v.n}</td><td>{Math.round(v.tokens_per_task)}</td><td>{v.seconds_per_task.toFixed(1)}</td></tr>)}</tbody></table>}
  </details></Card>;
}
