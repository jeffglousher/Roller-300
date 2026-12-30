"""Screen the R06 installation against the current M3 body bounds, without editing CAD."""
import json

import lighting
import verify as v


def check():
    record = v.get("../../design/modular-fit/M3/views.json")
    for name in ("model", "old", "m2", "script"):
        source = record[name]
        v.require(v.identity(v.ROOT / source["path"]) == source, source["path"])
    v.require(record["old"]["path"] == "design/modular-drive/M2/assembly.json", "M2 parent")
    v.require(record["status"] == "replayed", "M3 replay")
    m2 = json.loads((v.ROOT / record["old"]["path"]).read_bytes())
    original = {"M3/spine": m2["spine"]}
    for side in ("left", "right"):
        original.update({side + "/" + name: i for name, i in m2[side].items()})
    swaps = record["substitutions"]
    ids = {name: swaps.get(str(i), i) for name, i in original.items()}
    v.require(len(ids) == len(set(ids.values())) == 77, "installed bodies")
    v.require(set(map(str, ids.values())) == set(record["poses"]), "M3 body mapping")
    machine = v.boxes(dict(ids=ids, poses=record["poses"]))
    hub, _ = v.instrument_limits()
    current = v.screen((hub, machine))
    earlier = v.get("geometry.json")
    for field in ("contact_candidates", "lift_44_candidates"):
        v.require(current[field] == earlier[field], "changed M3 candidates: " + field)
    v.require(not any(c["possible_obstructions"] for c in current["cases"][:4]), "optics")
    v.require("M3/spine" in current["cases"][4]["possible_obstructions"], "wide control")
    offsets = [row for row in lighting.study((hub, machine)) if row["pattern"] == "offset"]
    expected = [row for row in v.get("shadows.json") if row["pattern"] == "offset"]
    v.require(json.loads(json.dumps(offsets)) == expected, "four-LED shadows changed")
    print("PASS: 37 R06 bodies against 77 M3 bounds. Open sightlines, unchanged contact")
    print("and lift candidates, four-LED masks unchanged. No M3 solid clearance claim.")


if __name__ == "__main__":
    v.verify()
    check()
