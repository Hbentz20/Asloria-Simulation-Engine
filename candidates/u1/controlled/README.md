# Controlled U1 integration · Local review only

Read Integration.md and Verification.md. The implementation is the complete isolated sims/ tree. The exact prior replay is stored as accepted.zip. That nested archive contains the original engine, frozen fixtures, native tests, expected results, provenance and the original reports. The older reports describe earlier milestones.

## Reproduce the controlled verification

Extract this outer ZIP to a fresh folder and open the controlled directory. Use CPython 3.12.16, GNU patch and sha256sum. The verification requires no installed Python packages, network or API access. Keep Python assertions enabled. Run only these commands for the controlled scope.

```sh
sha256sum -c INPUTS.sha256
sha256sum -c ENGINE.sha256
python3 -I -S -B verify.py
sha256sum -c OUTPUTS.sha256
```

verify.py reconstructs the engine from the pinned base with zero fuzz, verifies identical files, then places an exact copy of the integrated tree in the temporary replay's required driver directory. Imports are checked against that copy. It keeps expected results separate and discards its temporary workspace. It replaces generated files in evidence/. Stop on the first failed command. The historical campaign entry points are outside this replay.

## Patch layout

For a static review, read patches/positional.patch and patches/review-delta.diff. The former is the original accepted positional patch. The latter shows only the supplemental differences from the accepted sidecars and original loader. It is provided for inspection and should not be stacked with session.patch.

For patch reconstruction, the base is native/frozen/sims/ in accepted.zip, excluding project_legacy.py, a regression-only historical engine. From a clean parent of sims/, apply positional.patch and then session.patch with GNU patch -p1 --fuzz=0. The second patch adds the complete sidecars and updates the loader’s expected digest. verify.py performs this reconstruction automatically in scratch. The unchanged five campaign modules and four changed or added modules are all pinned by ENGINE.sha256.

The host owns decisions on legal reach, eligibility, completed rest, encounter end and supplied actions. Recovery evidence uses the existing travel member helper. Native engine statistics count native attacks. Consult the evacuation trace for treatment and bandage use. Discard an unsupported branch. No live copy was installed, no policies were changed and no deployment is included.
