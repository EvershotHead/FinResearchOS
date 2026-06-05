"""MethodologyLookupTool - Search docs for methodology explanations."""
import os
import re
from typing import Any

from .base import BaseAITool

DOCS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "..", "docs")


class MethodologyLookupTool(BaseAITool):
    """Tool for looking up methodology documentation."""

    name = "methodology_lookup"
    description = "查询项目文档中的方法论说明，解释金融指标、模型和分析方法"
    input_schema = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "查询问题（如 'ICIR 是什么？'）",
            },
            "top_k": {
                "type": "integer",
                "description": "返回结果数量",
                "default": 5,
            },
        },
    }

    def __init__(self):
        self._docs_cache: dict[str, str] = {}
        self._load_docs()

    def _load_docs(self):
        """Load documentation files into cache."""
        doc_files = [
            "model_methodology.md",
            "architecture.md",
            "data_dictionary.md",
            "ai_copilot.md",
            "ai_safety.md",
            "tool_calling.md",
        ]

        for filename in doc_files:
            filepath = os.path.join(DOCS_DIR, filename)
            if os.path.exists(filepath):
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        self._docs_cache[filename] = f.read()
                except Exception:
                    pass

        # Also load README
        readme_path = os.path.join(DOCS_DIR, "..", "README.md")
        if os.path.exists(readme_path):
            try:
                with open(readme_path, "r", encoding="utf-8") as f:
                    self._docs_cache["README.md"] = f.read()
            except Exception:
                pass

    def run(self, tool_input: dict, context: dict | None = None) -> dict:
        """Execute methodology lookup."""
        query = tool_input.get("query", "")
        top_k = tool_input.get("top_k", 5)

        if not query:
            return self._error_result("查询问题不能为空")

        try:
            matches = self._search_docs(query, top_k)

            return self._success_result(
                summary={"query": query, "matches_found": len(matches)},
                data={"matches": matches},
                citations=[{"source": m["source"], "section": m.get("section", "")} for m in matches],
                display_type="text",
            )
        except Exception as e:
            return self._error_result(f"查询文档失败: {str(e)}")

    def _search_docs(self, query: str, top_k: int) -> list[dict]:
        """Search documentation for relevant sections."""
        query_lower = query.lower()
        query_terms = set(re.findall(r'\w+', query_lower))

        # Remove common stop words
        stop_words = {"的", "是", "什么", "怎么", "如何", "为什么", "the", "is", "what", "how", "why"}
        query_terms -= stop_words

        matches = []

        for filename, content in self._docs_cache.items():
            # Split into sections
            sections = self._split_sections(content)

            for section_title, section_content in sections:
                # Calculate relevance score
                score = self._calculate_score(query_terms, section_title, section_content)

                if score > 0:
                    # Get preview (first 200 chars)
                    preview = section_content[:200].strip()
                    if len(section_content) > 200:
                        preview += "..."

                    matches.append({
                        "source": filename,
                        "section": section_title,
                        "content": section_content[:500],  # Limit content length
                        "content_preview": preview,
                        "score": round(score, 3),
                    })

        # Sort by score and return top_k
        matches.sort(key=lambda x: x["score"], reverse=True)
        return matches[:top_k]

    def _split_sections(self, content: str) -> list[tuple[str, str]]:
        """Split markdown content into sections."""
        sections = []
        current_title = "Introduction"
        current_content = []

        for line in content.split("\n"):
            if line.startswith("##"):
                # Save previous section
                if current_content:
                    sections.append((current_title, "\n".join(current_content).strip()))
                current_title = line.lstrip("#").strip()
                current_content = []
            else:
                current_content.append(line)

        # Save last section
        if current_content:
            sections.append((current_title, "\n".join(current_content).strip()))

        return sections

    def _calculate_score(self, query_terms: set, title: str, content: str) -> float:
        """Calculate relevance score for a section."""
        score = 0.0
        title_lower = title.lower()
        content_lower = content.lower()

        for term in query_terms:
            # Title match (higher weight)
            if term in title_lower:
                score += 2.0

            # Content match
            count = content_lower.count(term)
            if count > 0:
                score += min(count * 0.5, 3.0)  # Cap at 3.0 per term

        return score
