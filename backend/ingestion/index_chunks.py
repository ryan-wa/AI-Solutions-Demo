import os, lancedb
import pyarrow as pa
from services.embed import embed
from ingestion.parse_chunks import pdf_to_chunk_records

DB_PATH = "data/index/lancedb"
PDF_DIR = "data/docs"

def main():
    os.makedirs(DB_PATH, exist_ok=True)
    db = lancedb.connect(DB_PATH)
    if "chunks" in db.table_names():
        tbl = db.open_table("chunks")
    else:
        schema = pa.schema([
            ("chunk_id", pa.string()),
            ("doc_id", pa.string()),
            ("company", pa.string()),
            ("ticker", pa.string()),
            ("page_start", pa.int32()),
            ("page_end", pa.int32()),
            ("section", pa.string()),
            ("text", pa.string()),
            ("vector", pa.list_(pa.float32(), 1536)),
            ("metadata", pa.string()),
        ])
        tbl = db.create_table("chunks", schema=schema)

    for fn in os.listdir(PDF_DIR):
        if not fn.lower().endswith(".pdf"): continue
        path = os.path.join(PDF_DIR, fn)
        records, meta = pdf_to_chunk_records(path)
        if not records:
            print(f"[skip] no chunks from {fn}")
            continue
        doc_id = records[0]["doc_id"]
        try:
            tbl.delete(f"doc_id = '{doc_id}'")
        except Exception:
            pass
        import json
        for r in records:
            r["metadata"] = json.dumps(r["metadata"])
        vecs = embed([r["text"] for r in records])
        for r, v in zip(records, vecs):
            r["vector"] = v
        tbl.add(records)
        print(f"[ok] {fn}: {len(records)} chunks → {doc_id}")

if __name__ == "__main__":
    main()


