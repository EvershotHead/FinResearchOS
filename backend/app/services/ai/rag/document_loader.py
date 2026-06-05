"""Document loader for RAG system."""
import csv
import os
import uuid
from typing import Any


class DocumentChunk:
    """Represents a chunk of text from a document."""

    def __init__(self, content: str, document_id: str, metadata: dict = None):
        self.chunk_id = str(uuid.uuid4())[:8]
        self.document_id = document_id
        self.content = content
        self.metadata = metadata or {}

    def to_dict(self) -> dict:
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "content": self.content,
            "metadata": self.metadata,
        }


class DocumentLoader:
    """Load and chunk documents for RAG indexing."""

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 120):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def load_file(self, filepath: str) -> list[DocumentChunk]:
        """Load a file and return chunks.

        Args:
            filepath: Path to the file.

        Returns:
            List of DocumentChunk objects.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        filename = os.path.basename(filepath)
        ext = os.path.splitext(filename)[1].lower()

        document_id = f"doc_{uuid.uuid4().hex[:8]}"

        if ext == ".md":
            return self.load_markdown(filepath, document_id)
        elif ext == ".txt":
            return self.load_text(filepath, document_id)
        elif ext == ".csv":
            return self.load_csv_summary(filepath, document_id)
        elif ext == ".pdf":
            return self.load_pdf(filepath, document_id)
        else:
            raise ValueError(f"Unsupported file type: {ext}")

    def load_markdown(self, filepath: str, document_id: str = None) -> list[DocumentChunk]:
        """Load and chunk a markdown file."""
        if document_id is None:
            document_id = f"doc_{uuid.uuid4().hex[:8]}"

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        filename = os.path.basename(filepath)
        chunks = []

        # Split by sections (## headers)
        sections = self._split_markdown_sections(content)

        for section_title, section_content in sections:
            if not section_content.strip():
                continue

            # Further split long sections
            sub_chunks = self._split_text(section_content)

            for i, chunk_text in enumerate(sub_chunks):
                metadata = {
                    "source": filename,
                    "section": section_title,
                    "chunk_index": i,
                    "file_type": "markdown",
                }
                chunks.append(DocumentChunk(
                    content=chunk_text,
                    document_id=document_id,
                    metadata=metadata,
                ))

        return chunks

    def load_text(self, filepath: str, document_id: str = None) -> list[DocumentChunk]:
        """Load and chunk a text file."""
        if document_id is None:
            document_id = f"doc_{uuid.uuid4().hex[:8]}"

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        filename = os.path.basename(filepath)
        chunks = []

        sub_chunks = self._split_text(content)

        for i, chunk_text in enumerate(sub_chunks):
            metadata = {
                "source": filename,
                "section": "main",
                "chunk_index": i,
                "file_type": "text",
            }
            chunks.append(DocumentChunk(
                content=chunk_text,
                document_id=document_id,
                metadata=metadata,
            ))

        return chunks

    def load_csv_summary(self, filepath: str, document_id: str = None) -> list[DocumentChunk]:
        """Load a CSV file and create summary chunks."""
        if document_id is None:
            document_id = f"doc_{uuid.uuid4().hex[:8]}"

        filename = os.path.basename(filepath)
        chunks = []

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                headers = next(reader, [])
                rows = list(reader)

            # Create summary chunk
            summary = f"CSV 文件: {filename}\n"
            summary += f"列数: {len(headers)}\n"
            summary += f"行数: {len(rows)}\n"
            summary += f"列名: {', '.join(headers)}\n"

            # Sample first few rows
            if rows:
                summary += "\n前 3 行数据示例:\n"
                for row in rows[:3]:
                    summary += f"  {', '.join(row[:5])}{'...' if len(row) > 5 else ''}\n"

            metadata = {
                "source": filename,
                "section": "summary",
                "file_type": "csv",
                "n_rows": len(rows),
                "n_columns": len(headers),
            }
            chunks.append(DocumentChunk(
                content=summary,
                document_id=document_id,
                metadata=metadata,
            ))

        except Exception as e:
            metadata = {
                "source": filename,
                "section": "error",
                "file_type": "csv",
            }
            chunks.append(DocumentChunk(
                content=f"Error loading CSV {filename}: {str(e)}",
                document_id=document_id,
                metadata=metadata,
            ))

        return chunks

    def load_pdf(self, filepath: str, document_id: str = None) -> list[DocumentChunk]:
        """Load a PDF file (basic support)."""
        if document_id is None:
            document_id = f"doc_{uuid.uuid4().hex[:8]}"

        filename = os.path.basename(filepath)

        try:
            # Try using PyPDF2 if available
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(filepath)
                text = ""
                for page in reader.pages[:50]:  # Limit to 50 pages
                    text += page.extract_text() + "\n"
            except ImportError:
                return [DocumentChunk(
                    content=f"PDF 解析需要 PyPDF2 库。请安装: pip install PyPDF2",
                    document_id=document_id,
                    metadata={"source": filename, "file_type": "pdf", "error": "missing_dependency"},
                )]

            chunks = []
            sub_chunks = self._split_text(text)

            for i, chunk_text in enumerate(sub_chunks):
                metadata = {
                    "source": filename,
                    "section": f"page_chunk_{i}",
                    "file_type": "pdf",
                }
                chunks.append(DocumentChunk(
                    content=chunk_text,
                    document_id=document_id,
                    metadata=metadata,
                ))

            return chunks

        except Exception as e:
            return [DocumentChunk(
                content=f"Error loading PDF {filename}: {str(e)}",
                document_id=document_id,
                metadata={"source": filename, "file_type": "pdf", "error": str(e)},
            )]

    def _split_markdown_sections(self, content: str) -> list[tuple[str, str]]:
        """Split markdown into sections by headers."""
        sections = []
        current_title = "Introduction"
        current_content = []

        for line in content.split("\n"):
            if line.startswith("##"):
                if current_content:
                    sections.append((current_title, "\n".join(current_content)))
                current_title = line.lstrip("#").strip()
                current_content = []
            else:
                current_content.append(line)

        if current_content:
            sections.append((current_title, "\n".join(current_content)))

        return sections

    def _split_text(self, text: str) -> list[str]:
        """Split text into chunks with overlap."""
        if len(text) <= self.chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size

            # Try to break at sentence or paragraph boundary
            if end < len(text):
                # Look for paragraph break
                para_break = text.rfind("\n\n", start, end)
                if para_break > start + self.chunk_size // 2:
                    end = para_break + 2
                else:
                    # Look for sentence break
                    for sep in ["。", ".", "！", "!", "？", "?", "\n"]:
                        sent_break = text.rfind(sep, start, end)
                        if sent_break > start + self.chunk_size // 2:
                            end = sent_break + 1
                            break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move start with overlap
            start = end - self.chunk_overlap
            if start >= len(text):
                break

        return chunks
