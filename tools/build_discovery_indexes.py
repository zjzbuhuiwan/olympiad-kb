"""Rebuild derived lecture indexes without modifying proof records or tag assignments."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def save(path, obj):
    ending = "\r\n" if path.exists() and b"\r\n" in path.read_bytes() else "\n"
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline=ending)


def build(root=ROOT):
    folder = root/"research/lecture-imports/discovery"

    def load(name):
        return json.loads((folder/name).read_text(encoding="utf-8"))

    records = load("cases.json")
    tax = load("taxonomy.json")
    manifest = load("manifest.json")
    raw, canonical = {}, {}
    themes = {t["id"]: [] for t in tax["themes"]}
    nodes = {t["id"]: t["theme"] for t in tax["nodes"]}
    for record in records:
        want = {tax["raw_tag_to_canonical"][t] for t in record["tags"]}
        if set(record["canonical_tags"]) != want or record["tag_themes"] != sorted({nodes[k] for k in want}):
            raise ValueError("incorrect tag assignment: " + record["id"])
        for key,index in (("tags",raw), ("canonical_tags",canonical), ("tag_themes",themes)):
            for t in record[key]:
                index.setdefault(t,[]).append(record["id"])
    if set(tax["raw_tag_to_canonical"]) != set(raw):
        raise ValueError("taxonomy mismatch")
    stats = tax["stats"]
    stats.update(records=len(records),raw_tag_annotations=sum(map(len,raw.values())),
                 canonical_annotations=sum(map(len,canonical.values())),
                 theme_record_annotations=sum(map(len,themes.values())),
                 theme_count=len(themes),themed_tags=len(nodes))
    for prefix,index in (("raw",raw),("canonical",canonical)):
        singles = sum(len(v)==1 for v in index.values())
        stats[prefix+"_unique_tags"] = len(index)
        stats[prefix+"_singleton_tags"] = singles
        stats[prefix+"_reused_tags"] = len(index)-singles
    versions = load("statement-versions.json")+load("../lecture25/data/variants.json")
    version_ids = {v["id"] for v in versions if v["status"]=="reviewed_ai" and v.get("proof")}
    manifest["counts"].update(
        research_records=len(records),
        distinct_occurrences=len({r["occurrence_id"] for r in records}),
        distinct_canonical_candidates=len({r["canonical_id"] for r in records}),
        operations=sum(len(r["operations"]) for r in records),
        tags=len(raw),method_profiles=len(load("methods.json")),
        new_version_specific_proofs=sum(r["proof_ref"] in version_ids for r in records))
    for name, obj in (("tag-index",raw), ("canonical-tag-index",canonical), ("tag-theme-index",themes),
                      ("taxonomy",tax), ("manifest",manifest)):
        save(folder/(name+".json"),obj)
    return manifest["counts"]


if __name__ == "__main__":
    print(build())
