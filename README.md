# deed-anchor

Public anchor for [Deed](https://usedeed.me)'s transparency logs.

Deed keeps two append-only logs: a **registration log** (one entry each time a creator registers a work: its
SHA-256, who registered it and when) and an **audit log** (every action taken on a work, a match or a notice).
Deed signs a *head* of each log: one hash that commits to every entry so far.

A head that only Deed holds proves little, because Deed could rewrite its own history and sign again. This
repository is where the heads go so that Deed cannot do that quietly. Git history is itself a hash chain:
anyone who cloned this repository at any time can show which heads existed then.

## What is here

| File | What it is |
|---|---|
| `sth-<tree size>-<time>.json` | A signed Merkle tree head of the registration log, with RFC 3161 timestamp tokens from outside authorities when they answered |
| `audit-<entries>-<time>.json` | A signed head of the audit log's hash chain |
| `latest.json`, `audit-latest.json` | The newest head of each log (overwritten each time) |
| `ANCHORS.jsonl` | One line per head, in the order they were published. Append-only |

No file contains a creator's name, a work, a web address or any personal data: only hashes, sizes, times,
signatures and timestamp tokens.

## How heads get here

Deed's server signs. A scheduled job in this repository (`.github/workflows/anchor.yml`) asks the server for
the newest signed heads once an hour, adds any file it does not have yet and pushes. The push is never forced.
If the server ever returns different content for a head that is already published here, the job fails instead
of overwriting it: that would mean the log was rewritten, and the failure is the alarm.

## Checking a registration against a head

The evidence package Deed gives a creator contains the registration's log entry, an inclusion proof and the
head it was proven against. `EVIDENCE_FORMAT.md` in the Deed repository
(`docs/EVIDENCE_FORMAT.md`, <https://github.com/blksolodev/deed/blob/main/docs/EVIDENCE_FORMAT.md>; the
repository is private during the pilot, so the document also ships inside every evidence package) describes
the format and the offline verifier. In short:

1. Recompute the entry's hash and walk the inclusion proof to a root hash.
2. Find the head with that tree size in this repository and compare root hashes.
3. Check the head's Ed25519 signature with Deed's public key, and its timestamp tokens against the
   authorities' root certificates (DigiCert Trusted Root G4; FreeTSA root CA).
4. Check in this repository's history when that head was first committed.

## What this does not prove

It shows Deed published these heads and when. It does not show that Deed keeps only one log: that needs an
independent party that fetches and cosigns heads. A mirror helps: fork this repository and pull from time to
time. If a head here ever disappears or changes, your copy shows it.

Do not open pull requests with changes to head files; they will not be merged.
