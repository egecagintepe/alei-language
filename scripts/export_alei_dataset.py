"""Reproducible Alei v1.0 source-example export for research and teaching.

Usage:
    python scripts/export_alei_dataset.py --output /tmp/alei-examples.jsonl
    python scripts/export_alei_dataset.py --output /tmp/alei-examples.jsonl --check

Every exported item comes from a pinned source sentence. This is a small
*development* corpus, never an independent blind benchmark or verified
human-learning dataset. A green parser check is not a translation certificate.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from alei_language.corpus_review import read_reviewed_examples


def dataset_rows():
    for row in read_reviewed_examples():
        yield {
            "id": row["source_id"],
            "language": "Alei",
            "language_version": "1.0",
            "source_status": row["canonical_status"],
            "source_section": row["source_section"],
            "source_line": row["source_line"],
            "input": row["text"],
            "target_translation_tr": row["source_gloss_tr"],
            "record_type": "source_attested_example",
            "data_partition": "open_development",
            "review_provenance": row["review_authority"],
            "linguistic_review_status": row["linguistic_review_status"],
            "translation_review_status": row["translation_review_status"],
            "independently_verified": False,
            "blind_evaluation_eligible": False,
        }


def encode_export():
    content = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n"
                      for row in dataset_rows())
    return content.encode("utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, help="UTF-8 JSONL destination; default stdout")
    p.add_argument("--check", action="store_true", help="Compare output to existing file, without writing")
    args = p.parse_args(argv)
    if args.check and args.output is None:
        p.error("--check requires --output")
    payload = encode_export()
    if args.check:
        if not args.output.is_file() or args.output.read_bytes() != payload:
            print("Export differs or is absent", file=sys.stderr)
            return 1
        print("Verified deterministic export: " + hashlib.sha256(payload).hexdigest())
        return 0
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(payload)
        print("Wrote 101 source-backed development examples: "
              + str(args.output) + " sha256=" + hashlib.sha256(payload).hexdigest())
    else:
        sys.stdout.buffer.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
