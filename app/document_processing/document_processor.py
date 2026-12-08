import json
import re
from pathlib import Path
from typing import Any

import pymupdf
from docx import Document
from pptx import Presentation


class DocumentProcessor:
    """
    Reads documents and saves extracted text, metadata and images.

    Original source documents are never modified.
    """

    def __init__(self, output_directory: str = "Knowledge-Base/processed-documents"):
        self.reader_output = Path(output_directory)

    def _safe_name(self, filename: str) -> str:
        name = Path(filename).stem
        name = re.sub(r'[^\w.-]+', '_', name)
        return name.strip("._") or "document"

    def process(self, file_path: str) -> dict[str, Any]:

        source = Path(file_path)

        if not source.exists():
            raise FileNotFoundError(f"File not found: {source}")

        result = self._reader().read(str(source))

        document_folder = (
            self.reader_output / self._safe_name(source.name)
        )

        image_folder = document_folder / "images"

        document_folder.mkdir(parents=True, exist_ok=True)
        image_folder.mkdir(parents=True, exist_ok=True)

        # Save extracted text with available page/slide references.
        text_parts = []

        for index, section in enumerate(result["sections"], start=1):

            location = section.get(
                "location",
                f"Section {index}"
            )

            text_parts.append(
                f"\n\n{'=' * 60}\n"
                f"{location}\n"
                f"{'=' * 60}\n\n"
                f"{section.get('text', '')}"
            )

        text_content = "".join(text_parts).strip()

        text_file = document_folder / "document.txt"
        text_file.write_text(
            text_content,
            encoding="utf-8"
        )

        # Extract actual embedded images.
        images = self._extract_images(source, image_folder)

        # Save metadata separately.
        metadata = {
            "original_file_name": source.name,
            "original_file_path": str(source.resolve()),
            "file_type": result["file_type"],
            "title": result["title"],
            "character_count": result["character_count"],
            "page_count": result["page_count"],
            "slide_count": result["slide_count"],
            "section_count": len(result["sections"]),
            "detected_image_count": result["image_count"],
            "extracted_image_count": len(images),
            "images": images,
            "sections": result["sections"]
        }

        metadata_file = document_folder / "metadata.json"

        metadata_file.write_text(
            json.dumps(metadata, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

        return {
            "original_file": source.name,
            "output_directory": str(document_folder),
            "text_file": str(text_file),
            "metadata_file": str(metadata_file),
            "character_count": result["character_count"],
            "section_count": len(result["sections"]),
            "detected_image_count": result["image_count"],
            "extracted_image_count": len(images)
        }

    def _reader(self):
        from app.document_processing.document_reader import DocumentReader
        return DocumentReader()

    def _extract_images(
        self,
        source: Path,
        output_folder: Path
    ) -> list[dict[str, str]]:

        extension = source.suffix.lower()

        if extension == ".pdf":
            return self._extract_pdf_images(source, output_folder)

        if extension == ".docx":
            return self._extract_docx_images(source, output_folder)

        if extension == ".pptx":
            return self._extract_pptx_images(source, output_folder)

        return []

    def _save_image(
        self,
        output_folder: Path,
        filename: str,
        image_data: bytes,
        image_format: str,
        location: str
    ) -> dict[str, str]:

        image_format = image_format.lower().replace(".", "")

        if not re.fullmatch(r"[a-z0-9]+", image_format):
            image_format = "bin"

        image_path = output_folder / filename
        image_path = image_path.with_suffix(f".{image_format}")

        image_path.write_bytes(image_data)

        return {
            "file_name": image_path.name,
            "file_path": str(image_path),
            "location": location
        }

    def _extract_pdf_images(
        self,
        source: Path,
        output_folder: Path
    ) -> list[dict[str, str]]:

        extracted = []
        seen_xrefs = set()

        with pymupdf.open(source) as document:

            for page_number, page in enumerate(document, start=1):

                for image_number, image_info in enumerate(
                    page.get_images(full=True),
                    start=1
                ):

                    xref = image_info[0]

                    if xref in seen_xrefs:
                        continue

                    seen_xrefs.add(xref)

                    image = document.extract_image(xref)

                    saved = self._save_image(
                        output_folder,
                        f"page_{page_number}_image_{image_number}",
                        image["image"],
                        image["ext"],
                        f"Page {page_number}"
                    )

                    extracted.append(saved)

        return extracted

    def _extract_docx_images(
        self,
        source: Path,
        output_folder: Path
    ) -> list[dict[str, str]]:

        from zipfile import ZipFile

        extracted = []

        # DOCX is a ZIP archive. Extract every stored media file
        # instead of relying only on the main document relationships.
        with ZipFile(source, "r") as archive:

            media_files = sorted(
                name for name in archive.namelist()
                if name.startswith("word/media/")
                and not name.endswith("/")
            )

            for member in media_files:

                image_data = archive.read(member)
                original_name = Path(member).name

                image_format = Path(original_name).suffix.lstrip(".")

                if not image_format:
                    image_format = "bin"

                saved = self._save_image(
                    output_folder,
                    Path(original_name).stem,
                    image_data,
                    image_format,
                    f"DOCX package: {member}"
                )

                extracted.append(saved)

        return extracted

    def _extract_pptx_images(
        self,
        source: Path,
        output_folder: Path
    ) -> list[dict[str, str]]:

        extracted = []
        presentation = Presentation(source)

        for slide_number, slide in enumerate(
            presentation.slides,
            start=1
        ):

            for shape in slide.shapes:

                if not shape.shape_type == 13:
                    continue

                image = shape.image

                saved = self._save_image(
                    output_folder,
                    f"slide_{slide_number}_image_{len(extracted) + 1}",
                    image.blob,
                    image.ext,
                    f"Slide {slide_number}"
                )

                extracted.append(saved)

        return extracted


if __name__ == "__main__":
    print("Document Processor is ready.")
