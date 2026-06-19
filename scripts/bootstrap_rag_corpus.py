"""Bootstrap a Vertex AI RAG corpus with the sample documents in this folder.

Hands-on for Lecture 4 / slide 112: *"Add sample corpus suitable for your
agent teams."*

What it does
------------
1. Ensures the GCS bucket exists.
2. Uploads every file under ``scripts/rag_samples/`` (except this script and
   READMEs) to ``gs://<bucket>/rag-samples/``.
3. Ensures the RAG corpus exists (provisions one if needed).
4. Imports the uploaded files into the corpus.
5. Prints the corpus resource name — paste it into ``.env`` as ``RAG_CORPUS``
   and restart the app, then the ``research_team`` agent picks up the
   ``rag_retrieval`` tool automatically.

Run with:
    .venv/bin/python scripts/bootstrap_rag_corpus.py
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from google.cloud import storage

from app import config
from app.context.rag.rag_engine_handler import rag_engine_handler


SAMPLES_DIR = Path(__file__).parent / "rag_samples"
GCS_PREFIX = "rag-samples"


def _upload_samples(bucket_name: str) -> list[str]:
    """Upload every supported sample file and return its ``gs://`` URI."""
    client = storage.Client(project=config.GOOGLE_CLOUD_PROJECT)
    bucket = client.bucket(bucket_name)

    if not bucket.exists():
        raise RuntimeError(
            f"Bucket gs://{bucket_name} does not exist. Create it first via "
            "`gcloud storage buckets create`."
        )

    gcs_uris: list[str] = []
    for path in sorted(SAMPLES_DIR.iterdir()):
        if not path.is_file():
            continue
        if path.suffix.lower() not in {".md", ".txt", ".pdf", ".html"}:
            continue

        blob_name = f"{GCS_PREFIX}/{path.name}"
        blob = bucket.blob(blob_name)
        blob.upload_from_filename(str(path))
        uri = f"gs://{bucket_name}/{blob_name}"
        print(f"  uploaded → {uri}")
        gcs_uris.append(uri)

    return gcs_uris


async def main() -> None:
    print(f"[1/3] Uploading samples to gs://{config.GOOGLE_CLOUD_STORAGE_BUCKET}/{GCS_PREFIX}/ ...")
    gcs_uris = _upload_samples(config.GOOGLE_CLOUD_STORAGE_BUCKET)
    if not gcs_uris:
        print("No samples found — exiting.")
        return

    print("[2/3] Ensuring RAG corpus exists ...")
    corpus_name = rag_engine_handler.corpus_name
    if not corpus_name:
        raise RuntimeError("Corpus provisioning failed — see logs above.")
    print(f"  corpus: {corpus_name}")

    print(f"[3/3] Importing {len(gcs_uris)} file(s) into the corpus ...")
    result = await rag_engine_handler.import_files(gcs_uris)
    print(f"  result: {result}")

    print()
    print("Done. To activate the rag_retrieval tool, add this to your .env:")
    print(f"  RAG_CORPUS={corpus_name}")


if __name__ == "__main__":
    asyncio.run(main())
