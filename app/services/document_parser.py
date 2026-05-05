from __future__ import annotations

from pathlib import Path


class PlainTextDocumentParser:
    """Parse simple text formats without introducing heavy file dependencies."""

    supported_extensions = {".txt", ".md", ".markdown"}

    def parse(self, filename: str, content: bytes) -> str:
        extension = Path(filename).suffix.lower()
        if extension and extension not in self.supported_extensions:
            raise ValueError(
                "Unsupported file type. Use .txt, .md, or .markdown for this demo project."
            )

        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValueError("Only UTF-8 text files are supported in this demo project.") from exc

        normalized = text.strip()
        if not normalized:
            raise ValueError("Uploaded file is empty.")
        return normalized

