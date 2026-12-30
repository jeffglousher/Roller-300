"""Offline integration review checks. Optional isolated KiCad ERC and netlist readback."""
import csv
import hashlib
import json
import math
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REFIT = ROOT / "design/interior-refit-2026-10-10"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def verify_hash(path, sha):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == sha, f"Source changed: {path}")


def table(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    require(rows and all(None not in row and all(row.values()) for row in rows), name)
    return rows


def check_wiring(wires, harness, proposal, research):
    logical = {x["id"]: x for x in harness["logical_branches"]}
    require({x["branch"] for x in wires} == set(logical) and len(logical) == 10, "L01..10")
    require(logical["L05"]["first_article_connected_quantity"] == 0, "Unpowered article")
    require(len(wires) == len({tuple(x.values()) for x in wires}) == 47, "Schedule completeness")
    for w in wires:
        if w["signal"].startswith("3S"):
            require(w["to"] in {"E04 protected bus +", "FC regulator input", "servo BEC IN+",
                                 "Pi buck", "mux and sensor supply inputs"}, "Raw pack destination")

    def ends(branch):
        return {(x["from"], x["to"]) for x in wires if x["branch"] == branch}

    ports = research["interfaces"]["E02_original_Pixracer"]["published_ports"]
    expected = {1: "FC5", 2: "FC5", 3: "ISENSE", 4: "VSENSE", 5: "0V", 6: "0V"}
    for pin, net in expected.items():
        matches = [w for w in wires if w["to"] == f"POWER.{pin}"]
        require(len(matches) == 1 and matches[0]["signal"] == net, f"POWER {pin}")
        require(matches[0]["fit"] == ("monitor" if pin in (3, 4) else "drive"), "Sense path")
        label = {"FC5": "+5 V", "ISENSE": "CURRENT", "VSENSE": "VOLTAGE", "0V": "GND"}[net]
        require(ports["POWER"]["pins"][str(pin)].startswith(label), "POWER record drift")

    uart = harness["proposed_topology"]["L04_candidate_pin_map"]
    link = set()
    for row in uart:
        p, q = row["Pi_physical_pin"], row["Pixracer_TELEM2_pin"]
        link.add((f"Pi.{p}", f"TELEM2.{q}") if q != 2 else ("TELEM2.2", f"Pi.{p}"))
    require(link == {("Pi.8", "TELEM2.3"), ("TELEM2.2", "Pi.10"), ("Pi.6", "TELEM2.6")}, "UART")
    require(ends("L04") == link | {("TELEM2.1/4/5", "NC"), ("Pi.1/2/4/7", "NC")}, "UART NC")
    require(proposal["installation_architecture"]["Pi_interface"]["wired_header_physical_pins"]
            == [3, 5, 6, 8, 9, 10], "Header")
    mux = harness["proposed_topology"]["upstream_mux_pigtail_proposal"]
    for row in mux["JP1_to_C_I2C4"]:
        pi = {"GND": 9, "SDA": 3, "SCL": 5}[row["signal"]]
        require(any(x["from"] == f"Pi.{pi}" and x["via"] == f"C_I2C4.{row['cavity']}"
                    and x["to"] == f"JP1.{row['pad']}" for x in wires), "I2C chain")
    require({("C_I2C4.4", "NC"), ("SH0..3.2", "NC")} <= ends("L07"), "Sensor isolation")
    for out, side in [(1, "L"), (2, "R")]:
        mapping = {k: d for k, d in ends("L05") if k.startswith(f"OUT{out}.")}
        require(mapping == {f"OUT{out}.S": f"JR-{side}.S", f"OUT{out}.GND": f"JR-{side}.GND",
                            f"OUT{out}.+": "NC"}, f"Drive {out}")
        for suffix, source in [("+", "servo BEC +"), ("GND", "servo BEC -")]:
            require((source, f"JR-{side}.{suffix}") in ends("L05"), "BEC pair")
    require([x["branch"] for x in wires if x["from"] == "Pi USB OTG"] == ["L06"], "USB owner")
    require(all(x["fit"] == "omit" for x in wires if x["branch"] in {"L09", "L10"}), "Scope")


def check_cad(report, validation, params):
    require(report["source"] == validation["source_sha256"], "CAD report source")
    for file, sha in report["steps"].values():
        verify_hash(ROOT / file, sha)
    require(report["steps"]["hood"][1] ==
            validation["checks"]["current_native_closed_solids"]["461"]["sha256"], "Hood")
    donor = read(ROOT / "first-prints/interior-fit-gate-2026-10-12/native-coupon-validation.json")
    require(donor["source_sha256"] == validation["checks"]["current_cassette_layout"]
            ["native_query_source_sha256"], "Cassette transfer")
    require(any(s["source_body"] == 505 and s["sha256"] == report["steps"]["P08"][1]
                for s in donor["source_solids"]), "P08")
    for ref in params["connected_packing_proposals"]["references"]:
        if ref["id"] != "R_UART3":
            require(report["bounds_mm"][ref["id"]] == ref["bounds_xyz_mm"], ref["id"])
    pairs = {}
    ids = report["native_body_ids"]
    require(len(set(ids.values())) == len(ids), "Duplicate native body")
    for row in report["pairs"]:
        key = tuple(row["labels"])
        pair = row["native"]
        # Limo can return the closest points in either body order.
        require({pair["body_a"], pair["body_b"]} == {ids[x] for x in key},
                "Body identity")
        require(key not in pairs, "Duplicate pair")
        pairs[key] = pair["minimum_clearance_mm"]
        if key == ("P08", "power_lip"):
            require(pair["interfering"] and math.isclose(pair["overlap_volume_mm3"], 0.6), "Lip")
        else:
            require(not pair["interfering"] and pair["overlap_volume_mm3"] == 0 and pairs[key] > 0, key)
    require(len(pairs) == 26, "Pair count")
    for label, gap in [("R_USB_PWR", 0.1), ("power_lip", 0), ("power_slim", 0.1),
                       ("power_neck", 0.1), ("power_slim_neck", 1.1)]:
        require(math.isclose(pairs["P08", label], gap, abs_tol=1e-6), label)
    for label, gap in [("Pi_25", 11.28), ("Pix_25", 12.09), ("GPIO_exit", 8.80)]:
        require(round(pairs["hood", label], 2) == gap, label)
    images = read(REFIT / "single-hood-native-images.json")
    require(images["source_sha256"] == validation["source_sha256"], "Open capture revision")
    entry = next(x for x in images["captures"] if x["named_view"].startswith("39 "))
    verify_hash(ROOT / entry["path"], entry["sha256"])
    packing = next(c for c in read(REFIT / "captures.json") if c["name"].startswith("36 "))
    verify_hash(ROOT / packing["file"], packing["sha256"])


def check_carrier(report, original):
    require(report["source"] == original["source"] and report["step_sources"] == original["steps"],
            "Carrier source")
    verify_hash(ROOT / "design/positioning-allowance-review.json", report["positioning_sha256"])
    require(report["sense"]["sha256"] ==
            "a50dd280ba3c1bc97d0c53add8ae6d08bc5400e1846476801501f8799adbdc8f", "Sense model")
    bounds = report["bounds_mm"]
    require(bounds["carrier"] == [[-7,-57,158.5], [23,8,160.1]] and
            bounds["carrier_lift"] == [[-7,-57,158.5], [23,8,240.5]], "P08 datum")
    require(all(a-1e-5 <= b < c <= d+1e-5 for a,b,c,d in
                zip(bounds["module"][0], *report["sense"]["display_bounds_mm"], bounds["module"][1])),
            "Sense bounding box")
    ids, gaps = report["native_ids"], {}
    require(len(set(ids.values())) == len(ids), "Duplicate body")
    touch = {("P08","carrier"), ("carrier_lift","front_budget"), ("drive_plugs","front_mate_inboard")}
    for entry in report["pairs"]:
        key, pair = tuple(entry["labels"]), entry["native"]
        require(key not in gaps and {ids[n] for n in key} == {pair["body_a"], pair["body_b"]}, key)
        gaps[key] = pair["minimum_clearance_mm"]
        if key == ("carrier_lift", "front_mate_inboard"):
            require(pair["interfering"] and math.isclose(pair["overlap_volume_mm3"], 490), key)
        else:
            require(not pair["interfering"] and pair["overlap_volume_mm3"] == 0 and
                    (gaps[key] == 0 if key in touch else gaps[key] > 0), key)
    require(len(gaps) == 27 and touch <= gaps.keys(), "Carrier coverage")
    for a,b,gap in [("carrier_lift","front_mate_side",3), ("carrier_lift","front_body",2),
                    ("carrier_lift","front_mate_inboard",0), ("hood","sense",24.85),
                    ("hood","camera_high",2.41), ("hood","drive_plugs",8.07),
                    ("P08","sense",7.74), ("drive_plugs","sense",7.11),
                    ("front_mate_side","sense",10.55)]:
        require(round(gaps[a,b],2) == gap, (a,b))


def check_pins(rows):
    # Independent ordered expectations. The TELEM2 positive and both input
    # servo center contacts must never feed the motor bus through a cable.
    mapping = {
        "U1": "NC NC NC RESET_N SDA SCL ESP_TX ESP_RX NC NC NC IO3V3 GND ESP_VBUS",
        "J1": "NC ESP_RX ESP_TX NC NC GND", "J2": "LOGIC5 GND",
        "D1": "ESP_VBUS LOGIC5", "J3": "ACT GND",
        "R1": "IO3V3 SDA", "R2": "IO3V3 SCL",
        "J8": "GND SDA SCL RESET_N NC", "J9": "GND SDA SCL RESET_N NC",
        "J10": "SENS3V3 GND", "C1": "SENS3V3 GND", "R3": "SENS3V3 RESET_N",
        "U2": "GND GND RESET_N SD0 SC0 SD1 SC1 GND SD2 SC2 SD3 SC3 GND SCL SDA SENS3V3",
    }
    for i,side in enumerate("LR"):
        mapping[f"J{4+i}"] = f"PWM_{side} NC GND"
        mapping[f"J{6+i}"] = f"PWM_{side} ACT GND"
    for i in range(4):
        mapping[f"J{11+i}"] = f"GND SENS3V3 SD{i} SC{i}"
        mapping[f"R{4+2*i}"] = f"SENS3V3 SD{i}"
        mapping[f"R{5+2*i}"] = f"SENS3V3 SC{i}"
    expected = {(ref,str(i)):net for ref,nets in mapping.items()
                for i,net in enumerate(nets.split(),1)}
    require(len(expected) == len(rows) == 106 and
            {(r["ref"],r["pin"]):r["net"] for r in rows} == expected, "Carrier contacts")
    a_refs = {"U1","D1","R1","R2"} | {f"J{i}" for i in range(1,9)}
    for row in rows:
        require(row["board"] == ("A" if row["ref"] in a_refs else "B"), row)
        require(row["fit"] == ("DNP" if row["ref"] in {f"R{i}" for i in range(4,12)}
                               else "candidate"), row)
    return expected


def check_kicad(expected):
    import os
    import shutil
    import subprocess
    import tempfile
    import xml.etree.ElementTree as ET

    cli = shutil.which("kicad-cli") or str(Path(os.environ.get("LOCALAPPDATA", "")) /
                                         "Programs/KiCad/10.0/bin/kicad-cli.exe")
    # Work from an isolated copy so KiCad never touches a user's local settings.
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        for name in ("Roller.kicad_sch", "Roller.kicad_sym", "Roller.kicad_pro", "sym-lib-table"):
            shutil.copyfile(HERE / name, Path(td) / name)
        # Keep the launch directory outside the scratch copy. On Windows an
        # exiting child process can retain a lock on its working directory.
        for args in (["erc","--severity-all","--exit-code-violations","-o",Path(td)/"report.rpt"],
                     ["export","netlist","--format","kicadxml","-o",Path(td)/"pins.xml"]):
            subprocess.run([cli,"sch",*args,Path(td)/"Roller.kicad_sch"],cwd=HERE,check=True,timeout=60)
        doc = ET.parse(Path(td)/"pins.xml")
        actual = {}
        for net in doc.findall("./nets/net"):
            name = net.attrib["name"].lstrip("/")
            nc = name.startswith("unconnected-")
            nodes = net.findall("node")
            require(len(nodes) == 1 if nc else len(nodes) >= 2, name)
            for node in nodes:
                pin = (node.attrib["ref"], node.attrib["pin"])
                require(pin not in actual and ("no_connect" in node.attrib["pintype"]) == nc, pin)
                actual[pin] = "NC" if nc else name
        require(actual == expected, "KiCad contact or isolation differs from carrier-pins.csv")
        refs = {c.attrib["ref"]:c for c in doc.findall("./components/comp")}
        require(set(refs) == {ref for ref,_ in expected}, "Components")
        require(refs["U1"].findtext("value") == "XIAO ESP32-S3 Sense", "Sense target")
        require({r for r,c in refs.items() if c.find("property[@name='dnp']") is not None}
                == {f"R{i}" for i in range(4,12)}, "Downstream pull-up population")
        print("PASS native ERC and exported netlist, 29 references, 106 contacts, 8 DNP")


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kicad", action="store_true", help="Require native ERC and pin comparison")
    args = parser.parse_args()
    validation = read(REFIT / "validation-summary.json")
    proposal = read(REFIT / "electronics-installation-proposal.json")
    harness = read(REFIT / "harness-register.json")
    assembly = read(REFIT / "assembly-register.json")
    research = read(REFIT / "equipment-interface-research.json")
    params = read(ROOT / "parameters.json")
    selection = read(ROOT / "design/component-selection-milestone.json")
    require(not any([selection["complete"], selection["powered_test_release"],
                     validation["powered_release"], proposal["electrical_design_released"],
                     validation["whole_chassis_fit_released"]]), "Reconcile changed release status")
    require(validation["revision"] == "S31" and validation["features"] == 2818, "Revision")
    sha = validation["source_sha256"]
    verify_hash(ROOT / validation["source"], sha)
    require(sha == params["native_model"]["source_sha256"] == proposal["source_sha256"]
            == harness["canonical_sha256"] == assembly["canonical_sha256"], "Source bindings")
    verify_hash(ROOT / proposal["harness_source"]["path"], proposal["harness_source"]["sha256"])
    bom = {i["id"]: i for i in read(ROOT / "parts-sources.json")["bom"]["rows"]}
    inventory = table("inventory.csv")
    require(len(inventory) == len({i["id"] for i in inventory}) and
            {"M01", "E01", "E02", "E03", "E04", "S01", "S02", "S03", "S04",
             "H02", "H28", "H29"} <= {i["id"] for i in inventory}, "Inventory coverage")
    for row in inventory:
        if row["id"] in bom:
            for key, field in [("vehicle_qty", "needed"), ("owned_qty", "recorded_on_hand")]:
                qty = bom[row["id"]][key]
                require(row[field] == ("unknown" if qty is None else str(qty)), (row["id"], key))
    trial = ROOT / "work/DS12-6007-inline-2026-12-05"
    ds = read(trial / "PARTS.json")
    replay = read(trial / "bench-r4/desktop-replay.json")
    verify_hash(trial / ds["native"], replay["project"]["sha256"])
    require(replay["replay"]["error_count"] == 0 and replay["replay"]["views_unchanged"],
            "DS12 retained replay")
    require(any(x["role"] == bom["M01"]["model"] for x in ds["purchased_hardware"]), "DS12 actuator")
    check_wiring(table("wiring.csv"), harness, proposal, research)
    check_cad(read(HERE / "clearance.json"), validation, params)
    check_carrier(read(HERE / "carrier-fit.json"), read(HERE / "clearance.json"))
    pins = check_pins(table("carrier-pins.csv"))
    if args.kicad:
        check_kicad(pins)
    for url in re.findall(r'<img src="([^"]+)"', (HERE / "review.html").read_text(encoding="utf-8")):
        require((HERE / url).is_file(), f"Missing image {url}")
    for page in HERE.glob("*.md"):
        for url in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            if "://" not in url:
                require((HERE / url.split("#")[0]).is_file(), f"Missing {url}")
    print("PASS S31 and DS12 bindings, BOM quantities, L01-L10, 47 circuit rows, 26 static pairs")
    print("PASS Sense pin map and 27 carrier pairs including rejected inward plug. Live control and power on hold.")


if __name__ == "__main__":
    main()
