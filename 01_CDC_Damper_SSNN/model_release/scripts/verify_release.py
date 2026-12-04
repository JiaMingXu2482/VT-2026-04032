"""Release verification: manifest integrity and file-level SHA256 checks."""
import hashlib
import json
import os
import sys
from pathlib import Path

REL = Path(__file__).resolve().parent.parent
MAN = REL / "release_manifest.json"
SIDE = REL / "release_manifest.sha256"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    man = json.loads(MAN.read_text(encoding="utf-8"))
    side = SIDE.read_text(encoding="utf-8").split()[0]
    man_sha = sha(MAN)
    print("=== 1. 清单自身一致性 ===")
    print("  记录的清单 sha256 :", side)
    print("  实际计算          :", man_sha)
    ok_self = (man_sha == side)
    print("  一致 :", ok_self)

    print("\n=== 2. 逐文件哈希复验 (%d 个) ===" % len(man["files"]))
    bad = []
    for f in man["files"]:
        p = REL / f["path"]
        if not p.exists():
            bad.append((f["path"], "missing"))
            continue
        if sha(p) != f["sha256"]:
            bad.append((f["path"], "sha mismatch"))
        if p.stat().st_size != f["size_bytes"]:
            bad.append((f["path"], "size mismatch"))
    print("  失配文件数 :", len(bad))
    for b in bad:
        print("   !!", b)

    print("\n=== 3. 关键指标摘录 ===")
    fwd = man["models"]["forward"]
    print("  forward  %-20s params=%d seed=%d best_ep=%s sha=%s..."
          % (fwd["release_name"], fwd["params"], fwd["seed"],
             fwd["best_epoch_in_checkpoint"], fwd["sha256"][:12]))
    print("  load_test:", man["load_test"]["verdict"])
    print("  final_test_read:", man["final_test_read"])

    if not ok_self or bad:
        sys.exit(1)
    print("\nVERIFY PASS")


if __name__ == "__main__":
    main()
