"""Check the single R07 KiCad project in scratch space. Excludes the pending LED circuit."""
import csv
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def rows(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def check_parts(xml):
    pins = rows("core-pin-map.csv")
    expected = {(r["reference"], r["pin"]): r["net"] for r in pins}
    actual = {}
    doc = ET.parse(xml)
    for net in doc.findall("./nets/net"):
        name = net.get("name").lstrip("/")
        for node in net.findall("node"):
            key = node.get("ref"), node.get("pin")
            require(key not in actual, key)
            actual[key] = "NC" if name.startswith("unconnected-") else name
    require(len(pins) == len(actual) == 137 and expected == actual, "core contacts")
    require(actual["J1", "12"] == "NC", "update lighting status for GPIO18")
    parts = {}
    for row in rows("core-base-bom.csv"):
        refs = row["references"].split()
        require(len(refs) == int(row["qty"]), row)
        for ref in refs:
            require(ref not in parts, ref)
            parts[ref] = row["package"]
    comps = {c.get("ref"): c for c in doc.findall("./components/comp")}
    dnp = {r for r, c in comps.items() if c.find("property[@name='dnp']") is not None}
    require(dnp == set("J3 U2 R2 C3 C4 U6 C8 C9".split()), "unused groups")
    require(len(parts) == 18 and set(parts) == comps.keys() - dnp - {"H1", "H2"}, "population")
    for ref, package in parts.items():
        require(comps[ref].findtext("footprint").split(":")[-1] == package, ref)
    print("PASS: R07 core only. 137 contacts, 18 fitted parts, 8 DNP. Lighting pending.")


def check():
    cli = Path(shutil.which("kicad-cli") or Path(os.environ.get("LOCALAPPDATA", "")) /
               "Programs/KiCad/10.0/bin/kicad-cli.exe")
    env = os.environ.copy()
    share = cli.resolve().parents[1] / "share/kicad"
    if (share / "footprints").is_dir():
        for kind in ("FOOTPRINT", "SYMBOL"):
            env.setdefault("KICAD10_" + kind + "_DIR", str(share / (kind.lower() + "s")))
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name in ("Hub.kicad_pro", "Hub.kicad_sch", "Hub.kicad_pcb", "R300.kicad_sym",
                     "sym-lib-table"):
            shutil.copyfile(HERE / name, root / name)
        for args, out in [(["sch", "erc"], "erc.rpt"),
                          (["pcb", "drc", "--all-track-errors", "--refill-zones",
                            "--schematic-parity"], "drc.rpt"),
                          (["sch", "export", "netlist", "--format", "kicadxml"], "pins.xml")]:
            if out.endswith(".rpt"):
                args += ["--severity-all", "--exit-code-violations"]
            run = subprocess.run([cli, *args, "-o", out, "Hub.kicad_" + args[0]],
                                 cwd=root, env=env, timeout=90)
            if run.returncode and (root / out).exists():
                print((root / out).read_text("utf8")[:1800])
            run.check_returncode()
        check_parts(root / "pins.xml")


if __name__ == "__main__":
    check()
