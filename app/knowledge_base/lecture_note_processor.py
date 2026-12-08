import json
import re
from pathlib import Path

from app.document_processing.document_processor import DocumentProcessor


class LectureNoteProcessor:
    """Processes lecture notes and reference books into the Knowledge Base."""

    SUPPORTED_FORMATS = {".pdf", ".pptx", ".docx", ".txt"}

    def __init__(
        self,
        source_directory=None,
        output_directory="Knowledge-Base/processed-lecture-notes"
    ):
        self.source_directory = Path(
            source_directory or
            Path.home() / "Documents/Esoft/hnd/Lecture Note"
        ).expanduser()

        self.output_directory = Path(output_directory)

    @staticmethod
    def safe_name(value):
        """Create a filesystem-safe folder name."""
        value = re.sub(r"[^\w.-]+", "_", value)
        return value.strip("._") or "Other"

    def identify_unit(self, source_file):
        """Identify the unit from its parent folder."""

        folder_name = source_file.parent.name

        match = re.search(
            r"Unit\s*(\d+)",
            folder_name,
            re.IGNORECASE
        )

        if match:
            return f"Unit-{match.group(1)}"

        return "Other-Resources"

    def identify_resource_type(self, source_file):
        """Distinguish lecture notes from reference books."""

        filename = source_file.stem.lower()

        if any(word in filename for word in [
            "e-book",
            "ebook",
            "practitioner",
            "software engineering - by"
        ]):
            return "Reference-Books"

        return "Lecture-Notes"

    def process_all(self):
        """Process all supported files without modifying originals."""

        if not self.source_directory.exists():
            raise FileNotFoundError(
                f"Lecture folder not found: {self.source_directory}"
            )

        files = sorted(
            path for path in self.source_directory.rglob("*")
            if path.is_file()
            and path.suffix.lower() in self.SUPPORTED_FORMATS
        )

        print("\nLECTURE NOTES PROCESSING")
        print("========================")
        print(f"Source: {self.source_directory}")
        print(f"Supported files: {len(files)}")

        successful = 0
        failed = 0
        results = []

        for number, source_file in enumerate(files, start=1):

            unit = self.identify_unit(source_file)
            resource_type = self.identify_resource_type(source_file)

            source_folder = self.safe_name(
                source_file.parent.name
            )

            destination = (
                self.output_directory
                / unit
                / resource_type
                / source_folder
            )

            processor = DocumentProcessor(
                output_directory=str(destination)
            )

            print(
                f"\n[{number}/{len(files)}] "
                f"{source_file.name}"
            )

            try:
                result = processor.process(str(source_file))

                # Add classification information to metadata.
                metadata_path = Path(result["metadata_file"])

                with metadata_path.open(
                    "r",
                    encoding="utf-8"
                ) as file:
                    metadata = json.load(file)

                metadata["resource_type"] = resource_type
                metadata["unit"] = unit
                metadata["source_folder"] = source_file.parent.name
                metadata["source_path"] = str(source_file.resolve())

                with metadata_path.open(
                    "w",
                    encoding="utf-8"
                ) as file:
                    json.dump(
                        metadata,
                        file,
                        indent=4,
                        ensure_ascii=False
                    )

                successful += 1

                results.append({
                    "file": source_file.name,
                    "unit": unit,
                    "resource_type": resource_type,
                    "status": "SUCCESS"
                })

                print(
                    f"SUCCESS | {unit} | "
                    f"{metadata['section_count']} sections"
                )

            except Exception as error:

                failed += 1

                results.append({
                    "file": source_file.name,
                    "unit": unit,
                    "resource_type": resource_type,
                    "status": "FAILED",
                    "error": str(error)
                })

                print(f"FAILED: {error}")

        # Save processing report.
        self.output_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        report_path = self.output_directory / "processing_report.json"

        with report_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                results,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("\nPROCESSING SUMMARY")
        print("==================")
        print(f"Total files: {len(files)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Report: {report_path}")


if __name__ == "__main__":

    processor = LectureNoteProcessor()
    processor.process_all()
