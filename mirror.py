#!/usr/bin/env python3
"""Copy Provorum's hourly batches into this repository. Python 3.8+, no packages.

  python3 mirror.py            add new batches and finished Bitcoin proofs (GitHub runs this every hour)
  python3 mirror.py --check    compare every batch kept here with what provorum.com shows now; writes nothing

A batch file is written once. If the site ever shows another root or other hashes for a batch kept here, the run fails
and the file stays as it was.
"""
import hashlib, json, os, ssl, sys, time, urllib.request

BASE = os.environ.get("PROVORUM_BASE", "https://provorum.com").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))
TLS = ssl.create_default_context()
if not TLS.cert_store_stats()["x509_ca"] and os.path.exists("/etc/ssl/cert.pem"):
    TLS.load_verify_locations("/etc/ssl/cert.pem")  # Python from python.org on a Mac comes without root certificates


def get(path, raw=False):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + path, headers={"User-Agent": "provorum-ledger/1"}), timeout=60, context=TLS) as r:
                body = r.read()
            return body if raw else json.loads(body)
        except Exception:
            if i == 3:
                raise
            time.sleep(2 ** i)


def pages(path, after=0):
    out = []
    while after is not None:
        page = get(f"/api/v1/{path}?after={after}")
        out += page["items"]
        after = page["next"]
    return out


def root(hashes):
    level = [bytes.fromhex(h) for h in hashes]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def path_of(b, ext):
    return os.path.join(HERE, "batches", b["closed_at"][:7], f"{b['id']:06d}.{ext}")


def kept():
    out = {}
    for folder, _, names in os.walk(os.path.join(HERE, "batches")):
        for n in names:
            if n.endswith(".json"):
                with open(os.path.join(folder, n)) as f:
                    b = json.load(f)
                out[b["id"]] = b
    return out


def main():
    check = "--check" in sys.argv[1:]
    have, shown, wrong = kept(), {b["id"]: b for b in pages("anchors")}, []
    for i, b in have.items():
        if root([x["hash"] for x in b["picks"] + b["log"]]) != b["root"]:
            wrong.append(f"batch {i}: the copy here does not give its own root")
        if i not in shown:
            wrong.append(f"batch {i}: gone from the site")
        elif (shown[i]["root"], shown[i]["closed_at"]) != (b["root"], b["closed_at"]):
            wrong.append(f"batch {i}: the site now shows another root or time")
    new = [b for i, b in sorted(shown.items()) if i not in have]
    todo = [shown[i] for i in have if i in shown] if check else new
    added = 0
    if todo:
        picks = pages("ledger", min(b["picks"]["after_id"] for b in todo))
        log = pages("log", min(b["corrections"]["after_id"] for b in todo))
    for b in todo:
        part = lambda rows, r: [{"id": x["id"], "hash": x["hash"]} for x in rows if r["after_id"] < x["id"] <= r["last_id"]]
        copy = {"id": b["id"], "root": b["root"], "closed_at": b["closed_at"], "picks": part(picks, b["picks"]), "log": part(log, b["corrections"])}
        if check:
            for k in ("picks", "log"):
                now = {x["id"]: x["hash"] for x in copy[k]}
                bad = [x["id"] for x in have[b["id"]][k] if now.get(x["id"]) != x["hash"]]
                if bad:
                    wrong.append(f"batch {b['id']}: {k} entries removed or changed: {bad[:10]}")
        elif not copy["picks"] + copy["log"] or root([x["hash"] for x in copy["picks"] + copy["log"]]) != b["root"]:
            wrong.append(f"batch {b['id']}: its entries do not give its root")
        else:
            os.makedirs(os.path.dirname(path_of(b, "json")), exist_ok=True)
            with open(path_of(b, "json"), "w") as f:
                json.dump(copy, f, indent=1)
                f.write("\n")
            have[b["id"]] = copy
            added += 1
    proofs = 0
    if not check:
        for i, b in sorted(shown.items()):
            # .ots: the finished proof, saved once its Bitcoin block is known
            if i in have and b["ots"] and b["btc_height"] and not os.path.exists(path_of(b, "ots")):
                with open(path_of(b, "ots"), "wb") as f:
                    f.write(get(b["ots"], raw=True))
                proofs += 1
    print(f"{len(have)} batches here, {added} new, {proofs} new Bitcoin proofs")
    for w in wrong:
        print("WRONG", w)
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
