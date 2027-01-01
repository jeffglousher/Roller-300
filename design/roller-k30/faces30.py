"""Collect the K30 split edges from fresh native reads of both exported solids."""
from housing30 import D, k, Path, parts, preflight
from faces29 import read_plane


def collect():
    path = D / "split-edges.json"
    assert __debug__ and not path.exists()
    preflight()
    stock = parts()
    result = dict(runtime=k.runtime_receipt(), script=k.ref(Path(__file__)), profiles={})
    with k.NativeCadClient(timeout_seconds=150) as c:
        c.call("cad_new_project", {})
        maker = k.Maker(c)
        for role in ("frame", "lid"):
            step = stock[role]["step"]
            k.read(step)
            body = maker.import_step(role, k.ROOT / step["path"])
            before = maker.bodies()
            profile = read_plane(maker, body, 123)
            assert profile and before == maker.bodies()
            k.read(step)
            result["profiles"][role] = dict(step=step, edges=profile)
    preflight()
    k.save(path, result)
    print({role: len(row["edges"]) for role, row in result["profiles"].items()})


if __name__ == "__main__":
    collect()
