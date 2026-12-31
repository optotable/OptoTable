This is OptoTable, the main project. It was called LabSetup until 0.0.27; docs/PLAN.md, "The name", says where the old name stays. It is a Blood workspace (`workspace.blood` lists member packages).
The Rust LabSetup v0.0.27 (repository `QOR-Quantum-Optics-Room`) is the old version: reference only, never edited. New functions are designed here; see docs/PLAN.md, "This is the main project now".

- **Compiler: Blood 0.0.27, pinned.** Do not update it by the way. `.claude/skills/blood/SKILL.md` and docs/BLOOD-NOTES.md first, then code.
  Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
- **Check:** run `blood check` and `blood test` after edits (both auto-sync disk), and never two `blood` runs in this folder at once. `blood test lab_app -k "words of a name"` runs a few.
  Before a package also `python scripts/try_outside.py`, and the tests on Linux as an ordinary user.
- **Package:** `scripts/package_windows.ps1`, then `scripts/check_windows_package.ps1`; `sh scripts/package_linux.sh` on Ubuntu 22.04; `sh scripts/package_macos.sh` on a Mac.
  Never install the `.msi` on a PC in use: it replaces the LabSetup there. docs/RELEASE.md is a draft; publishing needs the owner's word each time.
- **Repository:** `optotable/OptoTable` on GitHub. All new work goes there. It gets no older history, and no co-author lines in commits.
- **Version:** `lab_system/version.blood`, the manifests of `lab_app` and `lab_cli`, and a heading in `library/CHANGELOG.md`. A test compares them.
- **Tests and trials** set `LABSETUP_BLOOD_DATA`, `LABSETUP_BLOOD_CACHE` and `LABSETUP_BLOOD_THEIRS` to temporary folders, so that no settings of the user change.
