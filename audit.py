#!/usr/bin/env python3
"""Reproduce the corpus comparisons in the Korean POS manuscript (Python 3.9+).

Reads unmodified source distributions. Does not download, rewrite, or redistribute
treebanks. Selection is independent of observed UPOS, except for the explicitly
reported UPOS columns in the output summaries.
"""

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ADJECTIVES = ["중요하다", "필요하다", "충분하다", "가능하다", "분명하다", "적절하다", "심각하다"]
VERBS = ["연구하다", "분석하다", "판단하다"]
COPULAR = ["일반적이다", "세계적이다", "전형적이다"]
FILES = {
    "GSD": [f"ko_gsd-ud-{split}.conllu" for split in ("train", "dev", "test")],
    "Kaist": [f"ko_kaist-ud-{split}.conllu" for split in ("train", "dev", "test")],
    "PUD": ["ko_pud-ud-test.conllu"],
}
FIELDS = ["id", "form", "lemma", "upos", "xpos", "feats", "head", "deprel", "deps", "misc"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_conllu(path):
    """Yield metadata and integer-ID rows; preserve every sentence occurrence."""
    metadata, rows = {}, []
    for line in path.read_text(encoding="utf-8-sig").splitlines() + [""]:
        if not line.strip():
            if rows:
                if "sent_id" not in metadata:
                    raise ValueError(f"Missing sent_id in {path.name}")
                yield metadata, rows
            metadata, rows = {}, []
        elif line.startswith("#"):
            if " = " in line:
                key, value = line[1:].strip().split(" = ", 1)
                metadata[key] = value
        else:
            columns = line.split("\t")
            if len(columns) != 10:
                raise ValueError(f"Expected 10 columns in {path.name}: {line!r}")
            if columns[0].isdigit():
                rows.append(dict(zip(FIELDS, columns)))


def locate(root, name):
    direct = root / name
    found = [direct] if direct.is_file() else sorted(root.rglob(name))
    if len(found) != 1:
        raise ValueError(f"Expected one {name} under {root}; found {len(found)}")
    return found[0]


def write_tsv(path, fields, records):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def native_pairs(row):
    forms, tags = row["lemma"].split("+"), row["xpos"].split("+")
    if len(forms) != len(tags):
        raise ValueError(f"Unaligned LEMMA/XPOS in selected row: {row}")
    return list(zip(forms, tags))


def native_pattern(row, citation):
    """Identify native structure first; UPOS is not consulted."""
    pairs = native_pairs(row)
    ending = ("다", "ef") if row["form"] == citation else (
        ("는", "etm") if citation in VERBS else ("ㄴ", "etm")
    )
    if pairs[-1] != ending:
        return "other"
    if citation in COPULAR:
        base = citation[:-3]  # remove 적이다
        if pairs == [(base, "ncn"), ("적", "xsn"), ("이", "jp"), ending]:
            return "jp"
    else:
        base = citation[:-2]  # remove 하다
        if pairs == [(base, "ncps"), ("하", "xsm"), ending]:
            return "xsm"
        if pairs == [(citation[:-1], "paa"), ending]:
            return "paa"
        if pairs == [(base, "ncpa"), ("하", "xsv"), ending]:
            return "xsv"
    return "other"


def locator(resource, path, metadata, rows, form=None):
    return {
        "resource": resource,
        "file": path.name,
        "sent_id": metadata["sent_id"],
        "token_ids": ",".join(row["id"] for row in rows),
        "form": form if form is not None else rows[0]["form"],
        "lemma": " | ".join(row["lemma"] for row in rows),
        "xpos": " | ".join(row["xpos"] for row in rows),
        "upos": "+".join(row["upos"] for row in rows),
        "deprel": rows[0]["deprel"],
        "head": rows[0]["head"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ud-root", type=Path, required=True)
    parser.add_argument("--pkt-dir", type=Path, required=True,
                        help="data directory from the original LDC2023T05 distribution")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)

    sources = {resource: [locate(args.ud_root, name) for name in names]
               for resource, names in FILES.items()}
    sources["PKT"] = sorted(args.pkt_dir.glob("*.conllu"))
    if not sources["PKT"]:
        raise ValueError("No *.conllu files in --pkt-dir")
    with (HERE / "input-manifest.tsv").open(encoding="utf-8") as handle:
        manifest = list(csv.DictReader(handle, delimiter="\t"))
    expected_hashes = {(row["resource"], row["file"]): row["sha256"] for row in manifest}
    actual_hashes = {(resource, path.name): sha256(path)
                     for resource, paths in sources.items() for path in paths}
    if actual_hashes != expected_hashes:
        different = sorted(key for key in actual_hashes.keys() | expected_hashes.keys()
                           if actual_hashes.get(key) != expected_hashes.get(key))
        raise ValueError(f"Source files differ from audited distributions: {different}")

    form_to_citation = {}
    for citation in ADJECTIVES + VERBS + COPULAR:
        adnominal = (citation[:-2] + "하는" if citation in VERBS else
                     citation[:-2] + "한" if citation in ADJECTIVES else
                     citation[:-2] + "인")
        for form in (citation, adnominal):
            form_to_citation[form] = citation

    totals = {}
    candidates = defaultdict(list)
    extended = []
    paradigm = Counter()
    for resource, paths in sources.items():
        sentence_count = word_count = 0
        for path in paths:
            for metadata, rows in read_conllu(path):
                sentence_count += 1
                word_count += len(rows)
                if resource == "PUD":
                    for left, right in zip(rows, rows[1:]):
                        if (int(right["id"]) == int(left["id"]) + 1
                                and left["form"].endswith("적")
                                and right["form"] == "인"
                                and "SpaceAfter=No" in left["misc"].split("|")
                                and right["head"] == left["id"]
                                and right["deprel"] == "cop"):
                            candidates[resource].append(locator(
                                resource, path, metadata, [left, right], left["form"] + right["form"]))
                else:
                    for row in rows:
                        if row["form"].endswith("적인"):
                            candidates[resource].append(locator(resource, path, metadata, [row]))
                if resource == "Kaist":
                    for row in rows:
                        if row["form"] not in form_to_citation:
                            continue
                        citation = form_to_citation[row["form"]]
                        record = locator(resource, path, metadata, [row])
                        record.update(citation=citation, native_pattern=native_pattern(row, citation))
                        extended.append(record)
                        if citation == "중요하다":
                            paradigm[(row["form"], row["lemma"], row["xpos"],
                                      row["upos"], row["deprel"])] += 1
        totals[resource] = {"sentences": sentence_count, "words": word_count}

    inventories = {resource: {r["form"] for r in records}
                   for resource, records in candidates.items()}
    three_shared = set.intersection(*(inventories[k] for k in ("GSD", "Kaist", "PUD")))
    shared = three_shared & inventories["PKT"]
    shared_records = [r for resource in sources for r in candidates[resource] if r["form"] in shared]
    shared_summary = []
    for resource in sources:
        counts = Counter((r["upos"], r["deprel"]) for r in shared_records if r["resource"] == resource)
        for (upos, deprel), count in sorted(counts.items()):
            shared_summary.append(dict(resource=resource, upos=upos, deprel=deprel, count=count))

    extended_counts = Counter((r["citation"], r["native_pattern"], r["upos"]) for r in extended)
    extended_summary = [dict(citation=c, native_pattern=p, upos=u, count=n)
                        for (c, p, u), n in sorted(extended_counts.items())]
    paradigm_summary = [dict(form=f, lemma=l, xpos=x, upos=u, deprel=d, count=n)
                        for (f, l, x, u, d), n in sorted(paradigm.items())]
    result = {
        "corpus_totals": totals,
        "three_resource_forms": sorted(three_shared),
        "shared_forms": sorted(shared),
        "shared_modifiers": shared_summary,
        "adjective_paradigm": paradigm_summary,
        "extended_segmentation": extended_summary,
        "extended_total": len(extended),
    }
    (args.output / "counts.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    fields = list(shared_records[0])
    write_tsv(args.output / "shared-modifier-records.tsv", fields, shared_records)
    write_tsv(args.output / "segmentation-records.tsv", fields + ["citation", "native_pattern"], extended)
    write_tsv(args.output / "shared-modifier-counts.tsv", ["resource", "upos", "deprel", "count"], shared_summary)
    write_tsv(args.output / "adjective-paradigm-counts.tsv", ["form", "lemma", "xpos", "upos", "deprel", "count"], paradigm_summary)
    write_tsv(args.output / "extended-segmentation-counts.tsv", ["citation", "native_pattern", "upos", "count"], extended_summary)

    expected = json.loads((HERE / "expected-counts.json").read_text(encoding="utf-8"))
    if result != expected:
        raise ValueError(f"Computed counts differ from the manuscript; inspect {args.output / 'counts.json'}")
    print("Verified source hashes, corpus totals, all three comparison tables and exact shared inventories.")
    print(f"Selected {len(extended)} segmentation rows and {len(shared_records)} shared-modifier occurrences/pairs.")


if __name__ == "__main__":
    main()
