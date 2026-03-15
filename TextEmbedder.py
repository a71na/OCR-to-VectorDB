import json

from nomic import embed

from DatabaseService import DatabaseService
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

db = DatabaseService()


class TextEmbedder:
    def __init__(self):
        # WICHTIG: gleiches Model wie AnythingLLM verwenden -> nomic-embed-text-v1
        self.model_name = "nomic-embed-text-v1"
        self.task_type = "search_document"

    def tokenize(self, pages, filename, connection, structure=None):
        # Markdown aus den einzelnen Seiten zusammensetzen
        full_markdown = "\n".join(pages)

        # Aufsplitten bei Überschriften auf Ebene 2 (##) oder 3 (###) -> meistens "§ 1 ..."
        # Beide Überschrift-Ebenen auf Paragraph mappen, falls die Formatierung kleiner ist
        headers_to_split_on = [
            ("#", "Dokument_Titel"),
            ("##", "Paragraph"),
            ("###", "Paragraph"),
        ]

        markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
        semantic_chunks = markdown_splitter.split_text(full_markdown)

        # Wenn ein Paragraph zu lang ist, wird er sanft geteilt -> Erhalt der Chunks beginnend mit dem §-Symbol
        text_splitter = RecursiveCharacterTextSplitter(
            # WICHTIG: gleiche Werte für Parameter wie AnythingLLM verwenden
            chunk_size=1500,
            chunk_overlap=150
        )

        final_chunks = text_splitter.split_documents(semantic_chunks)

        texts_to_embed = []
        db_records = []

        for i, chunk in enumerate(final_chunks):
            content = chunk.page_content
            header_meta = chunk.metadata

            # Kontext-Zeile/Metadaten-String generieren
            context_string = self.create_context_string(filename, header_meta)

            # Metadaten-String in jedem String vorne wegschreiben
            combined_text = f"{context_string}\n\n{content}"
            texts_to_embed.append(combined_text)

            # Record für die Vektordatenbank vorbereiten
            record = self.create_json_data_chunk(
                filename, combined_text, i, structure, header_meta, context_string
            )
            db_records.append(record)

        # Embeddings erzeugen und speichern
        print(f"   -> Generiere Embeddings für {len(texts_to_embed)} Paragraphen-Chunks...")
        embeddings = self.generate_embeds(texts_to_embed)

        for record, emb in zip(db_records, embeddings):
            db.insert_record(connection, record, emb)

    def create_context_string(self, filename, header_meta):
        # Einzelne Metadaten aus dem filename erzeugen
        # Filename ist wie folgt aufgebaut: YYYY-MM-DD_Objektkürzel_Vertragstyp_Vermieter_Mieter_Mieternummer.pdf
        creation_date, prop, contract_type, lessor, tenant, tenant_id = self.split_filename(filename)

        # Titel des Paragraphs speichern ("§ 1...")
        paragraph_title = header_meta.get("Paragraph", "")
        doc_title = header_meta.get("Dokument_Titel", "")

        # Metadaten-String für den Kontext zusammenbauen
        context_parts = []
        if doc_title:
            context_parts.append(f"Dokument: {doc_title}")

        # Wenn es ein §-Symbol gibt, wird es priorisiert
        if paragraph_title:
            context_parts.append(f"Abschnitt: {paragraph_title}")

        context_parts.append(f"Mieter: {tenant}")
        context_parts.append(f"Mieternummer: {tenant_id}")
        context_parts.append(f"Vermieter: {lessor}")

        return " | ".join(context_parts)

    def generate_embeds(self, all_chunks):
        # Embeddings mit dem obigen Model aus den Textchunks erzeugen
        result = embed.text(
            texts=all_chunks,
            model=self.model_name,
            task_type=self.task_type,
            inference_mode="local"
        )
        embeddings = result["embeddings"]

        # Ausgabe der Chunks in der Konsole
        for i, (chunk, emb) in enumerate(zip(all_chunks, embeddings)):
            print(f"--- Chunk {i} ---")
            print(chunk)
            print(f"Embedding shape: {len(emb)}")
            print(f"Embedding (erste 5 Werte): {emb[:5]}")
            print()

        return embeddings

    def create_json_data_chunk(self, filename, text_content, chunk_index, full_structure, header_meta, context_string):
        creation_date, prop, contract_type, lessor, tenant, tenant_id = self.split_filename(filename)

        # JSON Daten-Chunk als Record erzeugen
        json_data_chunk = {
            "title": filename,
            "docAuthor": "Alina Maier",
            "creationDate": creation_date,
            "property": prop,
            "contractType": contract_type,
            "lessor": lessor,
            "tenant": tenant,
            "tenantId": tenant_id,
            "chunk": chunk_index,
            "text": text_content,
            "paragraph_info": header_meta.get("Paragraph", "Allgemein"),
            "llm_context": context_string,
            "doc_structure": full_structure if chunk_index == 0 else None
        }

        # JSON Data-Chunk/Record in einer json-Datei speichern
        with open("C:/Users/Amsurfer01/Documents/output/" + filename[:-4] + "_chunk" + str(chunk_index) + ".json", "w",
                  encoding="utf-8") as file:
            json.dump(json_data_chunk, file, ensure_ascii=False, indent=2)

        return json_data_chunk

    def split_filename(self, filename):
        creation_date, prop, contract_type, lessor, tenant, tenant_id = filename.split("_")
        tenant_id = tenant_id[:-4]
        return creation_date, prop, contract_type, lessor, tenant, tenant_id
