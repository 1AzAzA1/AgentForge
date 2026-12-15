"""Сервер MCP читает один документ, указанный при запуске родителем."""
import re
import sys
from pathlib import Path


def passages(path: Path, query: str) -> str:
    words = set(re.findall(r"\w+", query.casefold()))
    if not words:
        return "Введите поисковые слова."
    ranked = []
    with path.open("rb") as source:
        data = source.read(2_000_001)
    if len(data) > 2_000_000:
        return "Документ больше 2 МБ. Выберите отдельную главу."
    for line_number, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        score = len(words.intersection(re.findall(r"\w+", line.casefold())))
        if score:
            ranked.append((-score, line_number, line[:1000]))
    return "\n".join(f"{path.name}:{number} | {line}" for _, number, line in sorted(ranked)[:5]) or "Совпадений нет."


def main():
    from mcp.server.fastmcp import FastMCP

    path = Path(sys.argv[1])
    server = FastMCP("documents")

    @server.tool()
    def search(query: str) -> str:
        """Найти цитаты в открытом документе."""
        return passages(path, query)

    server.run()


if __name__ == "__main__":
    main()
