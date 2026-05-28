import re
from pathlib import Path
from typing import Any

from bs4 import BeautifulSoup
from docx import Document as DocxDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter
from openpyxl import load_workbook
from pptx import Presentation
from pypdf import PdfReader

from app.core.config import get_settings

settings = get_settings()


class DocumentParser:
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        reader = PdfReader(file_path)
        text_parts = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        return "\n".join(text_parts)

    @staticmethod
    def parse_docx(file_path: str) -> str:
        doc = DocxDocument(file_path)
        return "\n".join([para.text for para in doc.paragraphs if para.text])

    @staticmethod
    def parse_xlsx(file_path: str) -> str:
        wb = load_workbook(file_path, data_only=True)
        text_parts = []
        for sheet in wb:
            for row in sheet.iter_rows(values_only=True):
                row_text = " | ".join([str(cell) if cell is not None else "" for cell in row])
                if row_text.strip():
                    text_parts.append(row_text)
        return "\n".join(text_parts)

    @staticmethod
    def parse_pptx(file_path: str) -> str:
        prs = Presentation(file_path)
        text_parts = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text_parts.append(shape.text)
        return "\n".join(text_parts)

    @staticmethod
    def parse_html(file_path: str) -> str:
        with open(file_path, encoding="utf-8") as f:
            soup = BeautifulSoup(f.read(), "lxml")
        for script in soup(["script", "style"]):
            script.decompose()
        return soup.get_text(separator="\n", strip=True)

    @staticmethod
    def parse_markdown(file_path: str) -> str:
        with open(file_path, encoding="utf-8") as f:
            return f.read()

    @staticmethod
    def parse_txt(file_path: str) -> str:
        with open(file_path, encoding="utf-8") as f:
            return f.read()

    @classmethod
    def parse(cls, file_path: str, file_type: str) -> str:
        ext = Path(file_path).suffix.lower()
        parsers = {
            ".pdf": cls.parse_pdf,
            ".docx": cls.parse_docx,
            ".xlsx": cls.parse_xlsx,
            ".xls": cls.parse_xlsx,
            ".pptx": cls.parse_pptx,
            ".ppt": cls.parse_pptx,
            ".html": cls.parse_html,
            ".htm": cls.parse_html,
            ".md": cls.parse_markdown,
            ".txt": cls.parse_txt,
            ".csv": cls.parse_txt,
        }
        parser = parsers.get(ext, cls.parse_txt)
        return parser(file_path)


class TextSplitter:
    def __init__(
        self,
        chunk_size: int = settings.default_chunk_size,
        chunk_overlap: int = settings.default_chunk_overlap,
    ):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
        )

    def split(self, text: str) -> list[dict[str, Any]]:
        chunks = self.splitter.split_text(text)
        return [{"id": i, "content": chunk, "metadata": {}} for i, chunk in enumerate(chunks)]


document_parser = DocumentParser()
text_splitter = TextSplitter()