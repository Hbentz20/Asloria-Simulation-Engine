# Asloria • U1 controlled engine integration

**18 December 2026 · For GPT and the creator · READY FOR DEPLOYMENT REVIEW**

U1 is integrated into an isolated copy of the maintained campaign simulation tree. It is disabled by default. All six required suites matched, including byte-identical native I5 and disabled-interface evidence. The positional engine is identical to the accepted candidate. The event binding and session contain limited additional safeguards, which are identified below for review.

**Decision boundary.** This recommendation covers the supplied engine revision, explicit evacuation actions and the deterministic handoff. It grants no deployment authority. U1 remains Draft. No changes were made to the source archive, the attached project engine, the live Bible, GitHub, n8n, Council agents or production. There were no stochastic runs, Gate A runs or paid calls.

## Base and target

The working tree was built from the archived expedition campaign’s seven simulation files. Each matched its counterpart in the accepted native replay. The calibration engine also matched the separately stored recalibrated engine. The older October project copy uses a different HP formula and was retained solely as a legacy control. This work does not claim an in-place update of any external checkout.

| Source or result | SHA-256 |
|---|---|
| Accepted ZIP | `0fdce4b8500992b052096c2a21da05f3472c82344e1ea7a3da5887f50d996ba6` |
| Original campaign calibration engine | `c3e39f926892cdc163df0c0153848e76a10a0fa648c6128c890ebb50d5018ec6` |
| Accepted and integrated positional engine | `7c284a202e14e037870fca1ad70f39974cfac490f9f990d2ec11e2dd15c79051` |
| Accepted event binding | `da8782d1ac98c92948676125b79d89d94e29925de3c2c018d0aa72db528d86d4` |
| Integrated event binding | `ea5bd1ec300d8a5fd7e749938b709e749b4c35731926df97a137938ba25952dc` |
| Integrated evacuation session | `da081d0b1f76d13e23c87e4124b6666a07546b63011901442bdc1cafd44b56ae` |
| Integrated tree revision, digest of ENGINE.sha256 | `fb4dcf9f61c1d6b20b2cbf98bd2a6d31842c289daae280962818aa63404ceae7` |

The exact implementation revision is the tree digest. The driver digest alone cannot identify the session safeguards. The package contains the untouched accepted ZIP and a separate review diff against that implementation. Both accepted module hashes were verified before applying changes.

**Frozen rule references** · [Bible 9032daae4985d5bbcfb9a4295726d51a9594f134](https://github.com/Hbentz20/Asloria-Design-Bible-Bridge/commit/9032daae4985d5bbcfb9a4295726d51a9594f134) · PRIMARY `asloria-full-2026-12-18-9ad2074f7e84ebaf` · Combat 63 · Core Rules 22 · Clarity and Conditions 4 · Skill Tests 65 · Decision log 21. The source identifiers were checked against the accepted archive. No new canonical review was conducted.

## File scope

| File in sims/ | Change |
|---|---|
| calibration_engine.py | Applied the accepted positional.patch without fuzz or offsets. The keyword-only events binding preserves live Fighters, exposes order, emits skipped patient slots and connects the encounter exit. The default branch retains original initialization, AI and initiative. |
| u1_events.py | Added the accepted binding with two limited guards. A foe needs a supplied target when a patient is screened. Unaccounted native displacement of a holder or held patient raises Unsupported. No target or movement consequence is chosen. |
| evacuation.py | Added the accepted session. Fixed ordinary Bleeding removal via trained Tend, bandage and notification of completed Brief Rest. Kept Ebb severity, survival costs and HP recovery separate. Added explicit refusals for unresolved requests. |
| travel_followup.py | Updated the campaign loader’s single expected engine digest. A different engine still fails its hash check. Its medical-policy defaults and simulation behavior are unchanged. |

The other five campaign files were byte-identical. The original seven-file base gained two modules. A clean patch reconstruction matched every integrated file. No combat damage, race HP, recovery arithmetic, initiative algorithm, character generation, travel rate or random stream was changed.

## Operation and limits

- Call `fight_pos(side1, side2)` or use `events=None` for legacy behavior. With an EvacuationEvents binding, supply initialized Fighters, the live session and explicit choices. No rescue decision is automated.
- A GM declaration controls encounter end. The existing session restores eligible Guard, preserves turn order and resolves pending patient slots before departure. Carrying does not add equipment to personal inventory. HP and Injury treatment are not granted during marching.
- The host calls `session.complete_brief_rest(qualified=True)` only after the rest rules are satisfied. This notification removes ordinary Bleeding. It provides no healing, treatment roll, clock advancement or rejoining. The campaign recovery helper remains responsible for the tested nightly outcome.
- Inputs requiring X01–X07 decisions stop explicitly. Discard an interrupted branch. Exception cleanup restores the temporary event binding and driver flags. It is not a rollback of game state already changed before an exception.
- The accepted scope covers a single casualty and the supported road legs. The review does not establish multi-day balance, new overland rulings, or autonomous rescue behavior.

## Review recommendation

The integrated copy is ready for a separate deployment review. Review the supplemental diff and the host’s Brief Rest notification point. No mechanical ruling or further test campaign is required for this scope. The package is held for creator authorization.
