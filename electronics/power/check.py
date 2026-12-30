"""Read-only verification of the power PCB's monitor sheet and calculation record."""
import argparse
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parent
SCHEMATIC = HERE / "Monitor.kicad_sch"
NETS = {
    "PACK_SAFE": "X1.1 U1.14 U1.15 U1.16",
    "BUS_ALL": "X1.2 U1.1 U1.2 U1.3 R3.1",
    "FC_5V3": "X1.3 U1.10 U2.8 J1.1 J1.2 C3.1 C4.1 R7.1",
    "FC_PG": "X1.4 R7.2 U2.3 U2.7",
    "GND": "X1.5 J1.5 J1.6 U1.6 U1.7 U1.8 U1.11 U2.4 U2.9 C1.2 C2.2 C3.2 C4.2 R2.2 R5.2 R6.2",
    "I_RAW": "U1.9 R1.1",
    "I_DIV": "R1.2 R2.1 C1.1 U2.1",
    "V_DIV": "R4.2 R5.1 R6.1 C2.1 U2.5",
    "I_SENSE": "R8.2 J1.3",
    "V_SENSE": "R9.2 J1.4",
}
PAIRS = ["U1.4 U1.5", "U1.12 U1.13", "R3.2 R4.1", "U2.2 R8.1", "U2.6 R9.1"]


def audit(cli):
    with tempfile.TemporaryDirectory() as work:
        xml = Path(work) / "nets.xml"
        erc = Path(work) / "erc.rpt"
        subprocess.run([cli, "sch", "erc", "--exit-code-violations", "-o", erc, SCHEMATIC], check=True)
        subprocess.run([cli, "sch", "export", "netlist", "--format", "kicadxml", "-o", xml, SCHEMATIC], check=True)
        doc = ET.parse(xml)
    nets = {n.get("name").lstrip("/"): {f"{p.get('ref')}.{p.get('pin')}" for p in n.findall("node")}
            for n in doc.findall("./nets/net")}
    for name, pins in NETS.items():
        assert nets.pop(name) == set(pins.split()), name
    assert sorted(sorted(v) for v in nets.values()) == sorted(sorted(p.split()) for p in PAIRS)
    parts = {p.get("ref"): p for p in doc.findall("./components/comp")}
    virtual = parts.pop("X1")
    for prop in ("exclude_from_bom", "exclude_from_board"):
        assert virtual.find(f"property[@name='{prop}']") is not None
    with (HERE / "bom.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            refs = row["references"].split()
            assert len(refs) == int(row["per_board"]) and 2 * len(refs) == int(row["two_boards"])
            for ref in refs:
                part = parts.pop(ref)
                assert part.findtext("value") == row["value"], ref
                assert part.findtext("fields/field[@name='MPN']") == row["mpn"], ref
                assert part.findtext("footprint"), ref
                assert part.find("property[@name='exclude_from_bom']") is None
    assert not parts
    assert {p.get("ref") for p in doc.findall("./components/comp") if p.findtext("value") == "5k10"} == {
        "R1", "R2", "R3", "R4", "R7"}
    assert {p.get("ref") for p in doc.findall("./components/comp") if p.findtext("value") == "2k20"} == {
        "R5", "R6", "R8", "R9"}
    assert doc.findtext("./components/comp[@ref='U1']/value") == "INA250A1PWR"
    assert doc.findtext("./components/comp[@ref='U2']/value") == "TMUX2821DSGR"
    assert all(doc.findtext(f"./components/comp[@ref='C{i}']/value") == "100n" for i in range(1, 5))


def screen():
    # Unloaded, steady state. Test each divider resistor independently at +/-1%.
    v_normal, v_fault, i_saturation = [], [], []
    for k in itertools.product((.99, 1.01), repeat=4):
        a, b, c, d = (r * t for r, t in zip((5100, 5100, 2200, 2200), k))
        i_saturation.append(5.5 * b / (a + b))
        low = 1 / (1 / c + 1 / d)
        v_normal.append(16 * low / (a + b + low))
        # At most one fault. Upper open or lower short yields zero.
        for hi, lo in [(a, low), (b, low), (a + b, c), (a + b, d)]:
            v_fault.append(16 * lo / (hi + lo))
    assert max(v_normal + v_fault + i_saturation) < 3.3
    mult = 1 + (5100 + 5100) / 1100
    amps = 1 / (.2 * .5)
    assert math.isclose(amps, 10) and round(mult, 5) == 10.27273
    return {
        "release": False, "measured": False,
        "source_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest()
                          for f in ("Monitor.kicad_sch", "RollerPower.kicad_sym", "bom.csv")},
        "nominal": {"BATT_VOLT_MULT": round(mult, 5), "BATT_AMP_PERVLT": amps,
                    "pin3_at_5A_V": 5 / amps, "pin4_at_12V6_bus_V": round(12.6 / mult, 6),
                    "shunt_loss_at_10A_W": 10**2 * .002,
                    "shunt_drop_at_10A_mV": 10 * 2,
                    "whole_package_loss_at_10A_W_typ": round(10**2 * .0045, 3),
                    "whole_package_drop_at_10A_mV_typ": 10 * 4.5,
                    "pin3_source_ohms_approx": 5100 / 2 + 2200,
                    "pin4_source_ohms_approx": round(1 / (1 / 10200 + 1 / 1100) + 2200, 1)},
        "unloaded_dc_upper_V": {
            "pin4_at_16V_bus": round(max(v_normal), 6),
            "pin4_at_16V_bus_one_R3_to_R6_fault": round(max(v_fault), 6),
            "pin3_at_5V5_amplifier_output_intact_R1_R2": round(max(i_saturation), 6)},
        "excludes": "ADC loading, wiring, transient or rail faults, switch timing, temperature and physical testing"
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", default="kicad-cli")
    parser.add_argument("--write", action="store_true", help="refresh checks.json after design review")
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Do not use -O")
    audit(args.cli)
    data = screen()
    report = HERE / "checks.json"
    if args.write:
        report.write_bytes((json.dumps(data, indent=2) + "\n").encode())
    assert json.loads(report.read_bytes()) == data, "stale check record"
    print("Verified 15 nets, 15 added placements and the existing POWER header. Physical release on hold.")
