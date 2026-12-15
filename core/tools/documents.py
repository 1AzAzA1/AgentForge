"""Поиск фрагментов в выбранном документе через локальный MCP-сервер."""
import sys

from core.tools.base import Tool, ToolError


class DocumentSearch(Tool):
    name = "search_document"
    description = "Найти строки в текстовом документе по словам запроса. При цитировании укажи файл и номер строки."
    parameters = {"type": "object", "properties": {
        "path": {"type": "string"}, "query": {"type": "string"}},
        "required": ["path", "query"]}

    async def run(self, ctx, **kwargs):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client

        path = ctx.resolve(kwargs["path"], must_exist=True)
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".csv"}:
            raise ToolError("Выберите текстовый документ (.md, .txt или .csv).")
        params = StdioServerParameters(command=sys.executable,
                                      args=["-m", "core.tools.document_server", str(path)])
        async with stdio_client(params) as streams, ClientSession(*streams) as session:
            await session.initialize()
            result = await session.call_tool("search", {"query": kwargs["query"]})
        return "\n".join(item.text for item in result.content if item.type == "text")
