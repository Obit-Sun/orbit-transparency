#!/usr/bin/env python3
"""Fetch Orbit's key log, recompute its Merkle root independently, check the log only grew,
then write latest.json and append to heads.jsonl. Exits non-zero (failing the workflow) if
anything doesn't add up, and leaves the previous record untouched."""
import hashlib, json, os, sys, urllib.request

API = "https://bchlfvjeyzciyfwlvaqr.supabase.co/rest/v1/rpc/"
KEY = "sb_publishable_xmUzdXjywCznLuQUKgn75Q_zzG1R5Ih"  # public key, read-only functions

def rpc(name, body):
    req = urllib.request.Request(API + name, data=json.dumps(body).encode(), method="POST",
        headers={"apikey": KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def leaf_hash(l):
    return hashlib.sha256(b"\x00" + f"orbit-kt-v1|{l['seq']}|{l['label']}|{l['value']}".encode()).digest()

def root(leaves):
    level = [leaf_hash(l) for l in leaves]
    if not level:
        return hashlib.sha256(b"").hexdigest()
    while len(level) > 1:
        level = [hashlib.sha256(b"\x01" + level[i] + level[i + 1]).digest() if i + 1 < len(level) else level[i]
                 for i in range(0, len(level), 2)]
    return level[0].hex()

def fail(msg):
    print("KEY LOG CHECK FAILED: " + msg)
    sys.exit(1)

head = rpc("kt_head", {})
leaves = rpc("kt_leaves", {"upto": head["size"]})
if len(leaves) != head["size"] or [l["seq"] for l in leaves] != list(range(1, head["size"] + 1)):
    fail("leaves are missing or out of order")
if root(leaves) != head["root"]:
    fail("root doesn't match the leaves")

prev = json.load(open("latest.json")) if os.path.exists("latest.json") else None
if prev:
    if head["size"] < prev["size"]:
        fail(f"log shrank from {prev['size']} to {head['size']}")
    if root(leaves[: prev["size"]]) != prev["root"]:
        fail("earlier entries were changed")
    if prev["size"] == head["size"]:
        print("No new keys since", prev["at"]); sys.exit(0)

json.dump(head, open("latest.json", "w"), indent=2)
open("latest.json", "a").write("\n")
with open("heads.jsonl", "a") as f:
    f.write(json.dumps(head, separators=(",", ":")) + "\n")
print("Published size", head["size"], "root", head["root"])
