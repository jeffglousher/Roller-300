"""Bounded read-only diagnosis of one temporary native floor witness."""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True
from verify_wheel_mount import ROOT, STUDY, model, bind, sha
from native_cad_client import NativeCadClient
from inspect_wheel_mount_local import Inspector
from refine_indoor_wheel import cylinder_z
from check_battery_corridors import occurrences, query


def main():
    source = STUDY / "native/Roller-300-NM1-wheel-mount-final.limo"
    assert sha(source) == "42e201c00810e80b10591972a0899b14702d8f99b01cbb3a3e8f94acd3e2218a"
    output = STUDY / "verification-floor-probe-diagnostic.json"
    assert not output.exists()
    text, original = model(source)
    record = {"source": bind(source), "helper": bind(Path(__file__)), "run_complete": False,
              "method": "Temporary native annular witness; inspect actual bounds before interpreting overlap", "physical_fit_qualified": False}
    def save():
        data = json.dumps(record, indent=2) + "\n"
        assert len(data.encode()) < 512 * 1024
        output.write_text(data, encoding="utf-8")
    save()
    with NativeCadClient(timeout_seconds=240) as client:
        print("Load stable final model for one localized floor-probe diagnosis", flush=True)
        loaded = client.call("cad_load_project_model", {"model_json": text})
        assert not loaded["scene"]["errors"]
        a = Inspector(client)
        a.ids = {b["id"] for b in a.bodies()}
        witness = cylinder_z(a, "VERIFY DIAGNOSTIC floor annulus", 12, 50.001, 54.499, -19, 57.5)
        bore = cylinder_z(a, "VERIFY DIAGNOSTIC floor annulus bore", 4.5, 49.9, 54.6, -19, 57.5)
        a.combine(witness, bore, "cut")
        record["bodies"] = [b for b in a.bodies() if b["id"] in [137, witness]]
        by = {v["body_id"]: v for v in occurrences(client, {witness, 137})}
        record["occurrences"] = by
        record["query"] = query(client, by[137], by[witness])
        save()
        print(json.dumps(record["bodies"]), flush=True)
        print(json.dumps(record["query"]), flush=True)
        after = json.loads(client.call("cad_project_model", {})["value"])
        for key in ["sketches", "extrudes", "body_features"]:
            assert after[key][:len(original[key])] == original[key]
        assert after["views"] == original["views"]
    record["run_complete"] = True
    record["saved_source_unchanged"] = sha(source) == record["source"]["sha256"]
    save()


if __name__ == "__main__":
    main()
