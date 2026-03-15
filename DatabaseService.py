import psycopg2

from datetime import datetime
import uuid
import json


class DatabaseService:
    def __init__(self):
        pass

    def connect_to_db(self):
        connection = psycopg2.connect(host="localhost", database="anythingllm", user="anythingllm",
                                      password="put your password here")
        return connection

    def insert_record(self, connection, json_dc, emb):
        cur = connection.cursor()

        unique_id = str(uuid.uuid4())
        namespace = "test-workspace-1"
        embedding = emb
        metadata = json.dumps(json_dc)
        created_at = datetime.utcnow()

        sqlstr = f"INSERT INTO anythingllm_vectors (id, namespace, embedding, metadata, created_at) VALUES (%s, %s, %s, %s, %s);"

        cur.execute(sqlstr, (unique_id, namespace, embedding, metadata, created_at))

    def close_connection_to_db(self, connection):
        connection.close()
