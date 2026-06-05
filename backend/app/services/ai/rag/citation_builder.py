"""Citation builder for RAG system."""


class CitationBuilder:
    """Build citations from RAG search results."""

    def build_citations(self, matches: list[dict]) -> list[dict]:
        """Build citations from search matches.

        Args:
            matches: List of search result dicts.

        Returns:
            List of citation dicts.
        """
        citations = []
        seen = set()

        for match in matches:
            source = match.get("source", "")
            section = match.get("section", "")

            # Deduplicate
            key = f"{source}:{section}"
            if key in seen:
                continue
            seen.add(key)

            citation = {
                "source": source,
                "section": section,
                "content_preview": match.get("content_preview", ""),
                "score": match.get("score"),
            }
            citations.append(citation)

        return citations

    def format_citations_text(self, citations: list[dict]) -> str:
        """Format citations as readable text.

        Args:
            citations: List of citation dicts.

        Returns:
            Formatted citation text.
        """
        if not citations:
            return ""

        lines = ["\n**引用来源：**\n"]
        for i, cit in enumerate(citations, 1):
            source = cit.get("source", "Unknown")
            section = cit.get("section", "")
            if section:
                lines.append(f"{i}. {source} / {section}")
            else:
                lines.append(f"{i}. {source}")

        return "\n".join(lines)

    def format_citations_markdown(self, citations: list[dict]) -> str:
        """Format citations as markdown.

        Args:
            citations: List of citation dicts.

        Returns:
            Formatted markdown citations.
        """
        if not citations:
            return ""

        lines = ["\n---\n", "### 引用来源\n"]
        for cit in citations:
            source = cit.get("source", "Unknown")
            section = cit.get("section", "")
            score = cit.get("score")

            line = f"- **{source}**"
            if section:
                line += f": {section}"
            if score:
                line += f" (相关度: {score:.2f})"
            lines.append(line)

        return "\n".join(lines)
