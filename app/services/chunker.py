from __future__ import annotations


class TextChunker:
    def __init__(self, chunk_size: int = 220, overlap: int = 40) -> None:
        self.chunk_size = chunk_size
        self.overlap = overlap

    def split(self, text: str) -> list[str]:
        normalized = " ".join(text.split())
        if len(normalized) <= self.chunk_size:
            return [normalized]

        chunks: list[str] = []
        start = 0
        while start < len(normalized):
            end = min(start + self.chunk_size, len(normalized))
            chunks.append(normalized[start:end].strip())
            if end >= len(normalized):
                break
            start = max(end - self.overlap, start + 1)
        return chunks

