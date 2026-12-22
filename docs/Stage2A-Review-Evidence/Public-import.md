# Public release assessment · HOLD
22 December 2026 · Proposed instructions only

The original docs/private-import.md describes a private repository. The creator’s public preference supersedes that plan for the simulation repository. Neither plan authorizes a push or visibility change. The current review package and this evidence packet should stay private.

## Recursive inspection of the pinned candidate
Inspected 59 outer entries and 55 inside candidates/u1/controlled/accepted.zip. CRC, duplicate names, traversal, symlinks, encryption, file types and UTF-8 payloads were checked. The 113 nonarchive entries were searched for key and token formats, credentials in URLs, password assignments, private keys, links, embedded binary content, sourcebook indicators and internal identifiers. No likely credential, PDF, sourcebook extract, full Bible mirror, unrelated GM file, cache or trial dump was identified. This is a pattern and file review with possible false negatives.

| Finding | Public disposition |
|---|---|
| experiments/source-index.json contains 49 workspace path matches | Publish logical source names and hashes only. |
| manifests/sources.json contains nine saved-file identifiers | Retain IDs in private custody. Publish package names and hashes. |
| accepted.zip contains Claude artifact references in native/frozen/reference/source.json and native/frozen/revisions.json | Keep that archive outside public Git. No access test performed. The references are identifiers, not evidence of credentials. |
| U1 reports, HTML and source ledgers link to the public Bible bridge | Review attribution and links. Allow only intentional public citations. |
| Stage 1A inventories, deployment notes and engine proof in this separate delivery | Internal review material. Exclude from public staging. |

## Proposed public procedure after separate authorization
1. Preserve both original checksums and immutable review artifacts privately. Build a fresh allowlisted export outside the archive and outside the Bible bridge. Never push an unsanitized branch, even temporarily.
2. Retain exact campaign source, fixtures and approved tests. Publish sanitized provenance and compact results, marking changed metadata as derived. Add the Labels.md README sentence and the two-part pin. Keep U1 private as a unit unless its separate public scope is approved. Its verifier needs the exact accepted.zip. Omitting it invalidates the self-contained U1 check, so label that verification private and avoid claiming public parity.
3. Regenerate the public file list, sizes and hashes, compare shared sources to this candidate, inspect the staged index and scan every nested archive. Verify an exported clean tree offline, including all required settings and deterministic checks. Retain the digest mapping privately. Review the exact public diff and obtain publication approval.
4. Only after approval create a separate empty public repository with workflows disabled. Push the reviewed initial commit only. Verify a clean clone and compare its files to the public manifest. No bridge, n8n, deployment or rules changes.
5. For ordinary mistakes revert and preserve history. Public copies can persist. If credentials surface, stop publication, revoke or rotate affected credentials and review exposure before continuing.
