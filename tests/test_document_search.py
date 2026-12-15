from core.tools.base import ToolContext, default_registry


async def test_cited_document_through_mcp(tmp_path):
    (tmp_path / "notes.txt").write_text("Материалы\nГарантия длится два года.", encoding="utf8")
    result = await default_registry().invoke("search_document", ToolContext(tmp_path),
                                             path="notes.txt", query="гарантия")
    assert "notes.txt:2 | Гарантия длится два года." in result
    assert "[ВНЕШНИЕ ДАННЫЕ" in result
