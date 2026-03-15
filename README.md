# Dokumentation des Prototyps
Auch wenn die finale Lösung auf Windows umgesetzt wurde, erfolgte eine erste Machbarkeitsüberprüfung unter Manjaro Linux.
Damit ist das RAG-System grundsätzlich plattformunabhängig. 
Im Folgenden wird genauer auf die verschiedenen Systemkomponenten und ihren Eigenheiten eingegangen:

## PostgreSQL 18 (Version: 18.0-2) mit der pgvector-Erweiterung 
Zu Beginn wurde PostgreSQL 18 lokal auf dem Surface installiert. Anschließend wurde eine Datenbank in pgadmin4 für 
AnythingLLM namens anythingllm angelegt. Um die Postgres-Datenbank um die vector-Extension zu erweitern, musste
pgvector selbst gebaut werden. Hierfür wurden zuerst Visual Studio 2022 und Git unter Windows installiert.
Daraufhin wurde die x64 Native Tools Kommandozeile als Administrator geöffnet und pgvector 0.8.1 Version von 
github geklont. Diese musste dann mit nmake gebaut werden. Damit man hier nicht in einen Fehler lief, musste das
Makefile mit dem Flag -DWIN64 unter CFLAGS angepasst werden. Nach einem Neustart konnte die Extension mit
`CREATE EXTENSION IF NOT EXISTS vector;`angelegt werden. Nun konnte die Datenbank-Tabelle namens anythingllm_vectors
für AnythingLLM mit folgendem Statement erzeugt werden:

~~~sql
CREATE TABLE IF NOT EXISTS anythingllm_vectors ( 
Id UUID primary key, 
Namespace TEXT, 
Embedding vector(768) -- Dimension 768 wegen dem Emebdding Model von nomic 
Metadata JSONB, -- erwarteter Datentyp von anythingLLM 
Created_at TIMESTAMP 
); 
COMMIT;
~~~

AnythingLLM erwartet für die Tabellenstruktur folgende Spalten: id [uuid], namespace [text], embedding [public.vector],
metadata [jsonb] und created_at [timestamp]. Dabei speichert namespace die Bezeichnung des Workspaces in AnythingLLM 
und embedding muss dieselbe Dimension besitzen wie das verwendete Embedding Model (hier: nomic-embed-text-v1 mit 
768 Dimensionen).

Anschließend wurde die PGVector-Datenbank mit AnythingLLM über den Postgres Connection String 
verknüpft. Die Vektordatenbank dient allgemein zum Speichern der Embeddings bestehend aus den Chunks der Vertragsdaten.

## pgadmin4 (Version 9.8) und DBeaver (Version: 25.2.3) 
Pgadmin4 diente zur administrativen Verwaltung der Vektordatenbank. DBeaver hingegen diente zum Ausführen von Statements
mit dem anythingllm-User.

## Docling (Version: 2.66.0) 
Es wurde sich für Docling als OCR-Tool entschieden. Hierfür ist in Python lediglich 
folgender Import notwendig:
~~~python
from docling.document_converter import DocumentConverter
~~~

## AnythingLLM (Version: 1.9.0) 
Dabei handelt es sich um ein All-in-one-Tool zur Bereitstellung eines User-Interfaces und zum Zusammenführen des lokal 
gehosteten LLMs sowie der eigenständig gefüllten Vektordatenbank. Damit AnythingLLM die eigene, lokale Vektordatenbank
verwendet, müssen einige Konfigurationen in der .env-Datei eingetragen werden, die im Folgenden genauer aufgeführt werden.

Es werden Informationen zum Embedding Model, zu Ollama und zur PGVector-Datenbank angegeben. Dazu zählen die
Modellbezeichnungen, Base Paths, Auswahl der Vektordatenbank, Connection String, Tabellenname und die genauen
Bezeichnungen der Embedding- und Metadaten-Spalten. 

Die .env-Datei liegt in folgendem Verzeichnis, sofern der Speicherort nicht verändert wurde: 
C:\Users\\[Benutzer]\AppData\Roaming\anyhtingllm-desktop\storage.

## Ollama (Version: 0.13.1) 
Ollama wurde unter Windows installiert und dient zum lokalen Hosten diverser Large Language Models wie mistral und
sauerkrautLM (lukasmalkmus/llama3-sauerkraut).

## PyCharm (Version: 252.26830.99) 
Der Prozess vom Einlesen der Referenzdokumente bis zum Speichern der Vektoren in der Datenbank wurde in Python
abgebildet. Für die Erstellung des Python-Codes wurde PyCharm als IDE verwendet.

## Identifizierte Probleme bei der Anbindung der PGVector-Datenbank in AnythingLLM
+ Der Aufbau der Datenbanktabelle muss der Struktur von AnythingLLM entsprechen 
+ Der Table Name in den Einstellungen von AnythingLLM muss mit dem der Datenbank übereinstimmen 
+ Die Metadaten sollten mindestens den Text der Chunks enthalten 
+ Die Anzahl der Token für das Chunking im Python-Code muss gleich groß wie die in AnythingLLM sein 
+ Das Modell zum Erzeugen von Embeddings muss gleich zu dem von AnythingLLM sein 
+ In der Spalte ‚namespace‘ in der Vector Table muss der Name des Workspaces hinterlegt sein 
+ Noch vor dem richtigen Setup der AnythingLLM-Anwendung muss die .env angepasst werden

## Identifizierte und umgesetzte Optimierungsmöglichkeiten 
+ LLM-Temperatur und Dokumentenähnlichkeitsschwelle angepasst (hier: 0.3 und 0.25)
+ Metadaten in der dafür vorgesehenen Spalte spezifiziert (unter anderem wurde die eindeutige Mieternummer mit angegeben)
+ Neues Embedding Model ausprobiert, das mehr Dimensionen hat (hier: nomic-embed-text-v1)
+ Chunking mit Overlap (schlussendlich wurde sich für 150 Zeichen bei 1500
Tokens entschieden)
+ Chunking Methode gewechselt (hier: Heading-Aware Chunking)
+ System Prompt optimiert 
+ Metadaten bei jedem Chunk vorneweg geschrieben 
+ TesseractOCR mit einem modernen OCR-Tool ersetzt (hier: Docling)
+ Anderes LLM als Ersatz für mistral AI (hier: sauerkrautLM)


## Quellenverzeichnis für die Entwicklung des Projekts
AnythingLLM Docs. (2026). Vector Databases. https://docs.useanything.com/features/vector-databases. 

Benito, M. (2025). Chunking-Strategien für KI- und RAG-Anwendungen. Datacamp. 
https://www.datacamp.com/de/blog/chunking-strategies. 

DeepWiki. (2025). Chat Streaming Engine. https://deepwiki.com/Mintplex-Labs/anything-llm/7.1-agent-configuration?with-vector-database. 

Educative. (2025). What is chunking in nltk? https://www.educative.io/answers/what-is-chunking-in-nltk. 

Ganesh, J. (2024). Understanding Chunking Algorithms and Overlapping Techniques in Natural Language Processing. Medium. 
https://medium.com/@jagadeesan.ganesh/understanding-chunking-algorithms-and-overlapping-techniques-in-natural-language-processing-df7b2c7183b2. 

Kastanya, O. (2025). How to Extract Text from Scanned PDF File using Tesseract OCR. Medium. 
https://obikastanya.medium.com/how-to-extract-text-from-scanned-pdf-file-using-tesseract-ocr-88ac107c8732. 

Kumar, D. (2024). Chunking Strategies. Medium. https://medium.com/@danushidk507/chunking-strategies-f93dbdec7634. 

Mintplex-Labs. (2025a). Index.js. github. https://github.com/Mintplex-Labs/anything-llm/blob/master/server/utils/vectorDbProviders/pgvector/index.js. 

Mintplex-Labs. (2025b). Setting up PGVector for AnythingLLM. github. https://github.com/Mintplex-Labs/anything-llm/blob/master/server/utils/vectorDbProviders/pgvector/SETUP.md. 

Moez, A. (2025). Python JSON-Daten: Ein Leitfaden mit Beispielen. Datacamp. https://www.datacamp.com/de/tutorial/json-data-python. 

Pratzner, A. (2025). In Dateien schreiben mit Python. https://www.python-lernen.de/in-dateien-schreiben.htm. 

Qi, P., Zhang, Y., Zhang, Y., Bolton, J., & Manning, C. D. (2020). Stanza: A Python Natural Language Processing Toolkit 
for Many Human Languages (Version 2). arXiv. https://doi.org/10.48550/ARXIV.2003.07082.

SBERT. (2025). Computing Embeddings. https://sbert.net/examples/sentence_transformer/applications/computing-embeddings/README.html. 

Skull and Zen. (2022). Stanza NLP TokenizeProcessor: The basics. Medium. https://medium.com/plain-simple-software/stanza-nlp-tokenizeprocessor-the-basics-4d857040ee56. 

SofTech, J. (2024). Optimizing Chunking Strategies for Retrieval-Augmented Generation (RAG) Applications with Python 
Implementation. Medium. https://jillanisofttech.medium.com/optimizing-chunking-strategies-for-retrieval-augmented-generation-rag-applications-with-python-c3ab5060d3e4. 

Stack Overflow. (2012). How can I iterate over files in a given directory? Stack Overflow. 
https://stackoverflow.com/questions/10377998/how-can-i-iterate-over-files-in-a-given-directory. 

Stanford NLP Group. (2020). Tokenization & Sentence Segmentation. https://stanfordnlp.github.io/stanza/tokenize.html#tokenization-and-sentence-segmentation. 

Tiger Data team. (2024). Using Pgvector With Python. Tiger Data. https://www.tigerdata.com/learn/using-pgvector-with-python.

## Verwendung von KI-Tools
| Phase im Prozess | Arbeitsschritt bzw. Zweck                                                                            | KI-Tool | Betroffene Teile der Arbeit | Prompts | Anmerkungen |
|------------------|------------------------------------------------------------------------------------------------------|---------|-----------------------------|---------|-------------|
| Entwicklungs des Prototyps | Unterstützung bei der Beseitigung von Fehlern und Problemen sowie beim Verständnis von Code-Snippets | ChatGPT, Gemini | Begleitende Funktionalität während des Entwicklungsprozesses | Pgvector ist nicht in der Liste. Ich bin dabei das lokal manuell zu bauen, doch nmake klappt nicht. Beim Selbstbauen mit nmake: fatal error U1077 x64 steht in Konflikt mit x86 (zielcomp). | ChatGPT und Gemini dienten als eine Art Code Buddy, um Fehler und Probleme effizient zu beseitigen und Code Snippets zu erklären.|
| Optimierung des Prototyps | Unterstützung bei der Optimierung von OCR und Chunking                                               | Gemini | Begleitende Funktionalität während des Entwicklungsprozesses | Wie funktioniert Docling dann lokal? (Ergebnis war neben einer Erklärung auch ein Codestück) | Es wurden Algorithmen zum Heading-Aware Chunking und Codestücke für den Einsatz von Docling übernommen. |
| Entwicklungs des Prototyps | Identifizierung der Tabellenstruktur in der Vektordatenbank und der Struktur der Metadaten           | DeepWiki | Begleitende Funktionalität während des Entwicklungsprozesses || DeepWiki lieferte Hinweise auf die Tabellen-Struktur und Struktur der Metadaten, die AnythingLLM erwartet. |
| Entwicklungs des Prototyps | Automatische Quellcodevervollständigung                                                              | PyCharm | Begleitende Funktionalität während des Entwicklungsprozesses || Dies diente der Zeitersparnis.|

