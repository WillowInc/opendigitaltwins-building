"""Show where a model lives and which relationships it can have.

For each model named, prints its file, its chain of ancestors, and every
relationship declared on the model or an ancestor: the relationship's name, the
model that declares it, its target (or "any twin" when it has none), and the
allowed values of its substance property where it has one.

    python .claude/skills/ontology-sample-diagram/scripts/show_model.py HotWaterDuctHeater HeatingCoil

Names are matched without regard to case or spaces, so "Heating Coil" and
"heatingcoil" both find HeatingCoil. A name that matches nothing lists the
models whose names contain it. Run from anywhere inside the repo. Standard
library only.
"""
import json
import os
import sys


def repo_root():
    d = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(d, "Ontology")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            sys.exit("Could not find the Ontology folder above " + os.path.abspath(__file__))
        d = parent


def short(dtmi):
    return dtmi.split(":")[-1].split(";")[0]


def key(name):
    return "".join(name.split()).lower()


def load(root):
    models, schemas = {}, {}
    for folder, _, files in os.walk(os.path.join(root, "Ontology")):
        for f in files:
            if not f.endswith(".json"):
                continue
            path = os.path.join(folder, f)
            try:
                with open(path, encoding="utf-8-sig") as fh:
                    doc = json.load(fh)
            except (ValueError, OSError):
                continue
            for m in doc if isinstance(doc, list) else [doc]:
                if not isinstance(m, dict) or "@id" not in m:
                    continue
                m["_path"] = os.path.relpath(path, root).replace("\\", "/")
                models[m["@id"]] = m
                for sc in m.get("schemas", []):
                    if isinstance(sc, dict) and "@id" in sc:
                        schemas[sc["@id"]] = sc
    return models, schemas


def parents(m):
    ext = m.get("extends", [])
    return [ext] if isinstance(ext, str) else list(ext)


def ancestry(models, dtmi):
    """The model, then its ancestors, nearest first, each once."""
    order, queue = [], [dtmi]
    while queue:
        cur = queue.pop(0)
        if cur in order or cur not in models:
            continue
        order.append(cur)
        queue.extend(parents(models[cur]))
    return order


def enum_values(schema, schemas):
    if isinstance(schema, str):
        schema = schemas.get(schema)
    if isinstance(schema, dict) and schema.get("enumValues"):
        return [str(v.get("enumValue", v.get("name"))) for v in schema["enumValues"]]
    return None


def contents(m):
    c = m.get("contents", [])
    return c if isinstance(c, list) else [c]


def is_type(item, kind):
    t = item.get("@type", [])
    return kind in ([t] if isinstance(t, str) else t)


def describe(models, schemas, dtmi):
    m = models[dtmi]
    chain = ancestry(models, dtmi)
    print("=" * 78)
    print(short(dtmi), " (" + dtmi + ")")
    print("  file:    ", m["_path"])
    print("  extends: ", " > ".join(short(a) for a in chain[1:]) or "(nothing)")
    print("  relationships it can have (source is this model):")
    seen = set()
    for anc in chain:
        for item in contents(models[anc]):
            if not isinstance(item, dict) or not is_type(item, "Relationship"):
                continue
            name = item.get("name")
            if name in seen:
                continue
            seen.add(name)
            target = short(item["target"]) if item.get("target") else "any twin"
            print("    {:<22} target: {:<24} declared on {}".format(name, target, short(anc)))
            for p in item.get("properties", []):
                values = enum_values(p.get("schema"), schemas)
                if values:
                    print("      {} values: {}".format(p.get("name"), ", ".join(sorted(values))))
    if not seen:
        print("    (none)")


def main():
    names = sys.argv[1:]
    if not names:
        sys.exit(__doc__)
    models, schemas = load(repo_root())
    by_key = {}
    for dtmi in models:
        by_key.setdefault(key(short(dtmi)), []).append(dtmi)
    missing = False
    for name in names:
        hits = by_key.get(key(name))
        if hits:
            for dtmi in hits:
                describe(models, schemas, dtmi)
            continue
        missing = True
        near = sorted(short(d) for k, ds in by_key.items() if key(name) in k for d in ds)
        print("=" * 78)
        print("No model named '{}'.".format(name))
        if near:
            print("  Models whose names contain it: " + ", ".join(near[:40])
                  + (" ... ({} in all)".format(len(near)) if len(near) > 40 else ""))
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
