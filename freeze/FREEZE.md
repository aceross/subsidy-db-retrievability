# Freeze record

Inputs frozen on 29 November 2026 from commit `3d08994c2809ce16ae59ebf791799fa647e26b0a`.

`FREEZE_MANIFEST.sha256` hashes the inputs of the main run. The coding sheet and the observations are not inputs.

Next:

1. Commit `freeze/FREEZE_MANIFEST.sha256` and `freeze/FREEZE.md`. That commit is the freeze.
2. Publish the manifest where its date can be checked independently, for example as an OSF registration or a Zenodo deposit, and note the location and timestamp on the coding sheet's Draw log tab. A private commit and a digest alone do not establish the chronology to readers.
3. If the pilots changed anything, build a fresh coding sheet at a new path for the main run. Then run the main records.
