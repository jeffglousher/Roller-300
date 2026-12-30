"""Offline R05 design checks. Run with --kicad to verify native connectivity."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as f:
        items = list(csv.DictReader(f))
    require(items and all(None not in row and None not in row.values() for row in items), name)
    return items


def contacts():
    pi = {2:"SYS_5V", 3:"SDA", 4:"SYS_5V", 5:"SCL", 8:"PI_TX", 10:"PI_RX",
          11:"MUX_RST", 13:"EN_A", 17:"PI_3V3", 22:"EN_B"}
    pi.update(dict.fromkeys([6, 9, 14, 20, 25, 30, 34, 39], "GND"))
    wiring = {
        "J1": " ".join(pi.get(i, "NC") for i in range(1, 41)),
        "J2": "GND V3A SDA_A SCL_A",
        "J3": "GND V3B SDA_B SCL_B",
        "J4": "NC FC_TX FC_RX NC NC GND",
        "U3": "GND GND MUX_RST INT_BIAS SDA_A SCL_A GND INT_BIAS SDA_B SCL_B NC SCL SDA PI_3V3",
        "U4": "SDA GND GND NC PI_3V3 SCL NC",
        "U5": "SYS_5V OPT_5V GND PI_3V3 SCL SDA PI_3V3 GND",
        "U6": "SCL PI_3V3 PI_3V3 SDA NC GND GND GND PI_3V3 PI_3V3 NC NC",
        "R4": "SYS_5V OPT_5V", "R5": "PI_TX FC_RX", "R6": "PI_RX FC_TX",
        "C5": "PI_3V3 GND", "R3": "PI_3V3 MUX_RST", "R7": "PI_3V3 INT_BIAS",
    }
    wiring.update({f"C{i}": "PI_3V3 GND" for i in range(6, 10)})
    for i, branch in enumerate("AB", 1):
        wiring[f"U{i}"] = f"OPT_5V GND EN_{branch} NC V3{branch}"
        wiring[f"C{2*i-1}"] = "OPT_5V GND"
        wiring[f"C{2*i}"] = f"V3{branch} GND"
        wiring[f"R{i}"] = f"EN_{branch} GND"
    expected = {(ref, str(i)): net for ref, line in wiring.items()
                for i, net in enumerate(line.split(), 1)}
    pins = rows("pin-map.csv")
    require(len(pins) == len(expected) == 137, "pin count")
    require({(r["reference"], r["pin"]): r["net"] for r in pins} == expected, "pin map")
    # The only physical GPIO changes are enables. The UART labels split at R5/R6.
    def header(source):
        return {(r["reference"], r["pin"]): (r["function"], r["net"])
                for r in source if r["reference"].startswith("J")}
    previous = header(rows("../pi-sensing-r04/pin-map.csv"))
    changes = {("J1","13"): "EN_A", ("J1","22"): "EN_B", ("J4","2"): "FC_TX", ("J4","3"): "FC_RX"}
    for key, value in changes.items():
        previous[key] = (previous[key][0], value)
    require(len(previous) == 54 and previous == header(pins), "connector assignment")
    # Decode address straps separately from the netlist test, using seven-bit IDs.
    high = lambda ref, pin: int(expected[ref, str(pin)] == "PI_3V3")
    devices = [0x70 + 2*high("U3", 2) + high("U3", 1),
               0x40 + high("U4", 3),
               0x40 + 4*high("U5", 8) + high("U5", 7),
               0x18 + high("U6", 3)]
    require(devices == [0x70, 0x40, 0x41, 0x19] and high("U6", 2), "sensor addresses")
    require(len(set(devices + [0x29])) == 5, "one selected head must coexist")
    bom = {}
    for part in rows("bom.csv"):
        refs = part["references"].split()
        require(int(part["qty"]) == len(refs), refs)
        for ref in refs:
            require(ref not in bom and part["part"] and part["package"], ref)
            require(part["side"] == ("mechanical" if ref.startswith("H") else
                                     "back" if ref == "J1" else "front"), ref)
            bom[ref] = part
    require(set(bom) == set(wiring) | {"H1", "H2"}, "BOM coverage")
    require(bom["R4"]["part"] == "SCRR0805SG-R100F", "shunt value")
    groups = {"depth_b": {"U2","R2","C3","C4","J3"}, "vibration": {"U6","C8","C9"},
              "holes": {"H1","H2"}}
    groups["base"] = set(bom).difference(*groups.values())
    for pop, refs in groups.items():
        require({r for r,p in bom.items() if p["population"] == pop} == refs, pop)
    require(len(groups["base"]) == 18 and rows("base-bom.csv") ==
            [p for p in rows("bom.csv") if p["population"] == "base"], "base build")
    for ref in ("R1","R2","R3","R5","R6","R7"):
        part = "RC0603FR-071KL" if ref in ("R5","R6") else "RC0603FR-0710KL"
        require(bom[ref]["part"] == part, ref)
    pos = rows("placement.csv")
    require(len(pos) == 17 and {r["Ref"] for r in pos} == groups["base"] - {"J1"},
            "placement coverage")
    for item in pos:
        require(item["Package"] == bom[item["Ref"]]["package"] and item["Side"] == "top",
                item["Ref"])
    return pins, bom


def check_native(pins, bom):
    cli = shutil.which("kicad-cli") or str(Path(os.environ.get("LOCALAPPDATA", "")) /
                                          "Programs/KiCad/10.0/bin/kicad-cli.exe")
    env = os.environ.copy()
    share = Path(cli).resolve().parents[1] / "share/kicad"
    if (share / "footprints").is_dir():
        for key, folder in (("FOOTPRINT", "footprints"), ("SYMBOL", "symbols")):
            env.setdefault("KICAD10_" + key + "_DIR", str(share / folder))
    with tempfile.TemporaryDirectory(dir=HERE) as scratch:
        target = Path(scratch)
        for name in ("RollerPi.kicad_sch", "RollerPi.kicad_pro", "RollerPi.kicad_pcb",
                     "R300.kicad_sym", "sym-lib-table"):
            shutil.copyfile(HERE / name, target / name)
        for args, dest in ((["sch", "erc"], "erc.rpt"),
                           (["pcb", "drc", "--all-track-errors", "--refill-zones",
                             "--schematic-parity"], "drc.rpt"),
                           (["sch", "export", "netlist", "--format", "kicadxml"], "pins.xml")):
            if dest.endswith(".rpt"):
                args += ["--severity-all", "--exit-code-violations"]
            src = target / ("RollerPi.kicad_" + args[0])
            subprocess.run([cli, *args, "-o", target / dest, src], cwd=HERE, env=env,
                           check=True, timeout=90)
        subprocess.run([cli, "pcb", "export", "pos", "--side", "both", "--format", "csv",
                        "--units", "mm", "--exclude-dnp", "--smd-only", "-o", target / "pos.csv",
                        target / "RollerPi.kicad_pcb"], cwd=HERE, env=env, check=True, timeout=90)
        require(rows(target / "pos.csv") == rows("placement.csv"), "native placement or DNP")
        doc = ET.parse(target / "pins.xml")
        actual = {}
        for net in doc.findall("./nets/net"):
            name = net.get("name").lstrip("/")
            nc = name.startswith("unconnected-")
            nodes = net.findall("node")
            require(len(nodes) == 1 if nc else len(nodes) >= 2, name)
            for n in nodes:
                key = n.get("ref"), n.get("pin")
                require(key not in actual and ("no_connect" in n.get("pintype")) == nc, key)
                actual[key] = (n.get("pinfunction"), "NC" if nc else name)
        expected = {(r["reference"], r["pin"]): (r["function"] + "_" + r["pin"], r["net"])
                    for r in pins}
        require(actual == expected, f"netlist mismatch {set(actual.items()) ^ set(expected.items())}")
        comps = {c.get("ref"): c for c in doc.findall("./components/comp")}
        require(comps.keys() == bom.keys(), "netlist BOM")
        require({r for r,c in comps.items() if c.find("property[@name='dnp']") is not None} ==
                {r for r,p in bom.items() if p["population"] in ("depth_b","vibration")},
                "schematic DNP")
        for ref, c in comps.items():
            require(c.findtext("footprint").split(":")[-1] == bom[ref]["package"], ref)
            if ref in ("R1", "R2", "R3", "R5", "R6", "R7"):
                require(c.findtext("value") == ("1k 1%" if ref in ("R5","R6") else "10k 1%"), ref)
            if ref == "R4":
                require(c.findtext("value") == "0.1R 1% 250mW", "shunt value")
            if ref.startswith("U"):
                require(c.findtext("value") == bom[ref]["part"], ref)
        print("PASS native ERC, DRC, schematic parity, all pins, BOM footprints, DNP and placement")


def fit():
    report = json.loads((HERE / "fit.json").read_bytes())
    params = json.loads((ROOT / "parameters.json").read_bytes())
    for path, digest in [(ROOT / "Roller-300.nbcad", report["source"]),
                         (HERE / "RollerPi.kicad_pcb", report["pcb"]),
                         (HERE / "RollerPi.step", report["step_sha256"])] + [
                             (ROOT / path, sha) for path, sha in report["steps"].values()]:
        require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, path)
    require(params["revision"] == "S31" and params["native_model"]["source_sha256"] == report["source"],
            "chassis revision")
    require(params["electronics_carrier"]["Pi_support_points_xy_mm"][:2] ==
            [[-3.5, -53.5], [-3.5, 4.5]], "P08 supports")
    pairs = {tuple(row["labels"]): row["native"] for row in report["pairs"]}
    conflicts = {("carrier", "pi_full_5p2"), ("hood", "gh_plus_2"), ("hood", "view"),
                 ("U4_air", "gh_wide"), ("C3_body", "gh_wide")}
    require(len(pairs) == len(report["pairs"]) == 36 and
            {k for k,v in pairs.items() if v["interfering"]} == conflicts, "trial outcomes")
    for k, item in pairs.items():
        require(item["overlap_volume_mm3"] > 0 if k in conflicts else
                item["minimum_clearance_mm"] > 0, k)
    for b, expected in (("gh", 7.264), ("sh_a", 7.569), ("sh_b", 7.502), ("gh_taller", 1.335)):
        require(abs(pairs["hood", b]["minimum_clearance_mm"] - expected) < 0.001, b)
    for a, b, gap in (("U4_air", "gh", 0.26), ("U5_power", "sh_a", 0.94),
                      ("U6_accel", "sh_b", 1.0), ("C3_body", "gh", 0.265),
                      ("R7_body", "sh_b", 0.35),
                      ("U3_leads", "sh_a", 0.22), ("C2_body", "sh_a", 0.305)):
        require(abs(pairs[a, b]["minimum_clearance_mm"] - gap) < 0.001, (a,b))
    x, _, _ = report["bounds_mm"]["view"][0]
    width = params["body"]["nominal_shaft_width_mm"]
    half = math.tan(math.radians(30))
    full = width / (2 * half)
    beyond = full + x - params["wheel_diameter"]/2
    require((width, x, round(full), round(beyond)) == (302, 60, 262, 199), "coverage")
    print(f"PASS 36 retained trial pairs including 5 conflicts. Ideal width {width} mm "
          f"at {full:.1f} mm from lens ({beyond:.1f} mm beyond wheel fronts).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kicad", action="store_true")
    options = parser.parse_args()
    pins, bom = contacts()
    print("PASS 137 contacts, 54 connector pins, 18 fitted parts, 8 DNP and 2 holes")
    fit()
    for document in ("README.md", "review.md"):
        for url in re.findall(r"\]\(([^)]+)\)", (HERE / document).read_text(encoding="utf-8")):
            if "://" not in url:
                require((HERE / url.split("#")[0]).is_file(), url)
    if options.kicad:
        check_native(pins, bom)
