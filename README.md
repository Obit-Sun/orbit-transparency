# Orbit key transparency log

[Orbit Co-Parenting](https://orbitcoparenting.co.uk) encrypts everything parents write end to end. To make sure nobody, including Orbit, can swap a parent's keys and read their messages, every parent's public keys go into an append-only log.

This repository is the public record of that log. Every hour, the workflow here:

1. fetches the log from Orbit,
2. recomputes its fingerprint (Merkle root) on GitHub's machines,
3. checks that the log only ever grew and nothing earlier changed,
4. records the result in `latest.json` and `heads.jsonl`.

The Orbit app reads `latest.json` from here, not from Orbit, and checks both parents' keys against it. Each parent's phone also checks that no keys other than its own have ever been published for that parent. This means parents are verified automatically, without having to contact each other.

## What's in the log

Only hashes. Each entry is `seq`, `label` and `value`:

- `label` = SHA-256 of `orbit-kt-label-v1|<account id>`
- `value` = SHA-256 of `orbit-kt-value-v1|<identity public key>|<history public key>`

There are no names, emails, children's details or message content, and nothing that identifies a family.

## Check it yourself

```
python3 scripts/publish.py
```

This fetches the current log from Orbit's public endpoints (`kt_head`, `kt_leaves`) and verifies it against `latest.json`.

- Leaf hash = SHA-256(0x00 ‖ `orbit-kt-v1|<seq>|<label>|<value>`)
- Node = SHA-256(0x01 ‖ left ‖ right), where an unpaired last node moves up unchanged
- An empty log is SHA-256("")

Security issues: security@orbitcoparenting.co.uk

Naina Labs Ltd · Registered in England and Wales, company 17568082 · ICO registration ZC296731
