from PdfConverter import PdfConverter
from TextEmbedder import TextEmbedder
from DatabaseService import DatabaseService

import os

if __name__ == "__main__":
    input_path = "C:/Users/Amsurfer01/Documents/input/"
    output_path = "C:/Users/Amsurfer01/Documents/output/"

    pdf_conv = PdfConverter()
    text_embedder = TextEmbedder()
    database_service = DatabaseService()

    # Verbinden mit der Datenbank "anythingllm"
    conn = database_service.connect_to_db()

    # Loop über den input-Ordner -> jede Datei soll in eine md-Datei umgewandelt werden
    for filename in os.listdir(input_path):
        print(f"--- Starte OCR für {filename} (das kann einen Moment dauern) ---")

        # Mittels Docling aus PDFs Markdowns und anschließend JSONs erzeugen
        (pages, filename, structure) = pdf_conv.convert_pdf_to_text(input_path, output_path, filename)

        print(f"--- OCR abgeschlossen. Starte Embedding für {filename} ---")

        # Verträge mithilfe von Header-Aware Chunking bei jeden ##-Headern aufsplitten
        if pages:
            text_embedder.tokenize(pages, filename, conn, structure)

    conn.commit()
    database_service.close_connection_to_db(conn)
