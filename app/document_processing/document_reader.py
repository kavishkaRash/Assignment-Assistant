from pathlib import Path
from typing import Any

import pymupdf
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from pptx import Presentation


class DocumentReader:
    """
    Extract structured text and metadata from PDF, DOCX, PPTX and TXT files.

    Original documents are never modified.
    """

    SUPPORTED_FORMATS = {".pdf", ".docx", ".pptx", ".txt"}

    def read(self, file_path: str) -> dict[str, Any]:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )

        if extension == ".pdf":
            result = self._read_pdf(path)

        elif extension == ".docx":
            result = self._read_docx(path)

        elif extension == ".pptx":
            result = self._read_pptx(path)

        else:
            result = self._read_txt(path)

        result["file_name"] = path.name
        result["file_path"] = str(path.resolve())
        result["file_type"] = extension.replace(".", "")
        result["character_count"] = sum(
            len(item["text"]) for item in result["sections"]
        )

        return result

    def _read_pdf(self, path: Path) -> dict[str, Any]:
        sections = []
        image_count = 0

        with pymupdf.open(path) as document:

            for page_number, page in enumerate(document, start=1):

                text = page.get_text("text").strip()

                images = page.get_images(full=True)
                image_count += len(images)

                sections.append({
                    "location": f"Page {page_number}",
                    "page_number": page_number,
                    "text": text,
                    "image_count": len(images)
                })

            return {
                "title": document.metadata.get("title") or path.stem,
                "page_count": len(document),
                "slide_count": None,
                "image_count": image_count,
                "sections": sections
            }

    def _read_docx(self, path: Path) -> dict[str, Any]:
        document = Document(path)
        sections = []
        image_count = 0

        # Preserve the order of paragraphs and tables.
        for element in document.element.body.iterchildren():

            if isinstance(element, CT_P):
                paragraph = Paragraph(element, document)
                text = paragraph.text.strip()

                # Detect inline and floating drawing elements.
                image_count += len(
                    element.xpath(".//w:drawing")
                )

                if text:
                    sections.append({
                        "location": "Document body",
                        "element_type": "paragraph",
                        "text": text
                    })

            elif isinstance(element, CT_Tbl):
                table = Table(element, document)
                rows = []

                for row in table.rows:
                    rows.append([
                        cell.text.strip()
                        for cell in row.cells
                    ])

                if rows:
                    table_text = "\n".join(
                        " | ".join(row) for row in rows
                    )

                    sections.append({
                        "location": "Document body",
                        "element_type": "table",
                        "text": table_text,
                        "rows": rows
                    })

        return {
            "title": path.stem,
            "page_count": None,
            "slide_count": None,
            "image_count": image_count,
            "sections": sections
        }

    def _read_pptx(self, path: Path) -> dict[str, Any]:
        presentation = Presentation(path)
        sections = []
        image_count = 0

        for slide_number, slide in enumerate(
            presentation.slides,
            start=1
        ):

            slide_content = []

            for shape in slide.shapes:

                if shape.shape_type == 13:
                    image_count += 1

                if shape.has_text_frame:
                    text = shape.text.strip()

                    if text:
                        slide_content.append(text)

                if shape.has_table:
                    table_rows = []

                    for row in shape.table.rows:
                        table_rows.append([
                            cell.text.strip()
                            for cell in row.cells
                        ])

                    table_text = "\n".join(
                        " | ".join(row)
                        for row in table_rows
                    )

                    if table_text:
                        slide_content.append(
                            "[TABLE]\n" + table_text
                        )

            sections.append({
                "location": f"Slide {slide_number}",
                "slide_number": slide_number,
                "text": "\n\n".join(slide_content),
                "image_count": sum(
                    1 for shape in slide.shapes
                    if shape.shape_type == 13
                )
            })

        return {
            "title": path.stem,
            "page_count": None,
            "slide_count": len(presentation.slides),
            "image_count": image_count,
            "sections": sections
        }

    def _read_txt(self, path: Path) -> dict[str, Any]:
        text = path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        return {
            "title": path.stem,
            "page_count": None,
            "slide_count": None,
            "image_count": 0,
            "sections": [{
                "location": "Text file",
                "text": text
            }]
        }


if __name__ == "__main__":
    print("Document Reader is ready.")
    print("Supported formats: PDF, DOCX, PPTX, TXT")
