import os
from pathlib import Path
from docling.document_converter import DocumentConverter


class PdfConverter:
    def __init__(self):
        self.converter = DocumentConverter()

    def convert_pdf_to_text(self, input_path, output_path, filename):
        if filename.endswith(".pdf"):
            # Dateipfad zusammenbauen
            full_path_obj = (Path(input_path) / filename).resolve()
            file_path_str = str(full_path_obj)

            try:
                print(f"Starte Verarbeitung von: {filename}")

                # Konvertieren der PDFs und Exportieren in Markdowns
                result = self.converter.convert(file_path_str)
                markdown_text = result.document.export_to_markdown()

                # Exportieren in JSON-Struktur
                full_json_structure = result.document.export_to_dict()
                self.save_markdown(filename, markdown_text, output_path)

                print(f"Fertig: {filename}")

                return ([markdown_text], filename, full_json_structure)

            except Exception as e:
                print(f"Fehler bei {filename}: {e}")
                import traceback
                traceback.print_exc()
                return None, filename, None

        return None, filename, None

    def save_markdown(self, filename, content, output_path):
        if not os.path.exists(output_path):
            os.makedirs(output_path)
        out_file = os.path.join(output_path, filename[:-4] + "_ocr.md")
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(content)