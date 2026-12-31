# How OptoTable 0.1.0 is published

**State on 2026-12-31:** the repository is public, and release `v0.1.0` (commit `5a2687e`) has the `.zip` and the `.tar.gz`. The `.msi` is held back until step 2
was done on a spare PC, so step 2, the `.msi` and the release in the old repository are still open. The owner decides about each step that others can see: pushing, tags, releases, the website.
Steps 1 and 2 publish nothing.

## Before: decisions of the owner

- **The name.** Nobody has checked whether OptoTable is free as a trademark or a web address. Do that before the first public release.
- **A patent.** Publishing the source can end the chance of one. If there is an idea to protect, ask a patent office first.
- **Who gets it.** The Rust versions offer every release that has an `.msi`, **also one that GitHub calls a pre-release**. So everyone who has LabSetup
  0.0.x is offered 0.1.0 from the moment its `.msi` is there. To let a few people try it first, publish only the `.zip` and the
  `.tar.gz`, and add the `.msi` later.
- **Old processors.** 0.1.0 needs AVX2 and the Rust versions did not. Someone with such a PC who presses *Update* has no working program afterwards, only a
  message why. The way back is to remove 0.1.0 and install v0.0.27. The release notes must say so at the top.
- **The licence** is AGPL version 3. Copies that others already have keep it, also when it is changed later.
- **The installer has no signature,** as before. Windows warns.
- **A real update was never tried,** neither from a Rust version nor from one Blood version to the next. Try both on a PC that may break, or in a
  virtual machine, before anybody else gets the `.msi` (step 2).

## 1. Check and build

Everything is committed, and the version is right in `lab_system/version.blood`, the two manifests and at the top of `library/CHANGELOG.md`.

```powershell
blood check
blood test
python scripts/try_outside.py
powershell -ExecutionPolicy Bypass -File scripts\package_windows.ps1
powershell -ExecutionPolicy Bypass -File scripts\check_windows_package.ps1
python scripts/check_old_processor.py build\package\OptoTable\optotable.exe
python scripts/check_old_processor.py build\package\OptoTable\optotable-cli.exe
```

On Ubuntu 22.04, as an ordinary user, from a fresh copy of the same commit: `blood check`, `blood test`, `sh scripts/package_linux.sh`. Unpack the archive
on a newer Linux and start both programs. macOS has no package until somebody started the program on a Mac.

Write down the SHA-256 of each file; the scripts print them. Build once and publish exactly those files.

## 2. Try the installer where it may go wrong

On a PC or virtual machine with Windows 10 or 11 that is not needed for work:

1. Install `LabSetup-0.0.27.msi`, start it, change some settings, save a bundle and a project, connect an AI agent.
2. Run `OptoTable-0.1.0.msi`. `C:\Program Files\LabSetup` must be gone, and `C:\Program Files\OptoTable` there. The Start menu and Installed apps have OptoTable once
   and LabSetup no more. A double click on a `.labsetup` file opens it. `optotable-cli --version` works in a new terminal, and `PATH` has no folder of LabSetup.
3. The first start shows the old settings and bundles. *Allow AI agents* is off. *Connect AI agents* changes the entry `labsetup` to `optotable`, and the agent works after a restart.
4. Remove 0.1.0, install 0.0.27 again: it has its settings, and opens the project that 0.1.0 saved.
5. For the update inside the program, make an installer with a higher number from a test branch, and a program whose `Source` names a server of the test
   network. Do not try it with a public release.

## 3. The repository

OptoTable has a new repository, `optotable/OptoTable`, public since 2026-12-31. It begins with one commit: the owner wants no older history in it (2026-12-31). `QOR-Quantum-Optics-Room` keeps its code, tags and releases:
LabSetup 0.0.x looks for updates only there. It is private since 2026-12-31, so nobody is offered anything until it is public again.

```powershell
# in the folder of this project
gh auth login -s workflow
gh repo create optotable/OptoTable --private --description "Plan optical tables and photonics setups in 3D and 2D"
git remote set-url origin https://github.com/optotable/OptoTable.git
git push -u origin main
# to show it to everybody (done on 2026-12-31):
gh repo edit optotable/OptoTable --visibility public --accept-visibility-change-consequences
```

- If it is ever private again, *Check for Updates* says that it could not check, because the program asks without an account.
- Everything that is pushed is public at once. Before that, on 2026-12-31 a search of all files found no private address, key or path.
- `.github/workflows/macos.yml` starts by hand only. A push does not start it.
- `docs/logo/social-preview.png` is for *Settings > Social preview* of the new repository.
- The website is https://optotable.github.io/. Its download section names the files, so it changes with every release.

## 4. The release

```bash
git tag -a v0.1.0 -m "OptoTable v0.1.0" && git push origin v0.1.0
gh release create v0.1.0 --draft --verify-tag --title "OptoTable v0.1.0" --notes-file notes.md \
    OptoTable-0.1.0.msi OptoTable-v0.1.0-windows-x64.zip OptoTable-v0.1.0-linux-x64.tar.gz
```

Leave out the `.msi` when only a few people shall try it first. `notes.md` is the part `v0.1.0` of `library/CHANGELOG.md`, with this above it:

> LabSetup is now called OptoTable and is written in the Blood language. This is an early version. Connect your AI agents again once, in Settings. **It needs a processor with AVX2** (Intel Core since 2013, AMD since 2015); on an
> older PC stay with v0.0.27. Without an NVIDIA card the processor draws the 3D view; on a slower PC it turns less smoothly. The settings of v0.0.27 are taken over once and
> stay where they are. To go back, remove 0.1.0 and install v0.0.27.

and the SHA-256 of the files below it. Download the files of the draft once more, compare the SHA-256, then publish. Nobody sees a draft before that, and no program offers it.

**For the people who have LabSetup 0.0.x** the same `.msi`, the same file with the same SHA-256, goes into a release `v0.1.0` of `QOR-Quantum-Optics-Room` as well,
with a line that OptoTable goes on in the new repository. Without it they are never offered OptoTable. From 0.1.0 on the program looks in the new repository.

Then, on a PC with v0.0.27 from the installer: *Check for Updates* offers 0.1.0 and installs it.

## 5. The way back

- **The release:** make it a draft again, or take the `.msi` out of it, in both repositories. From then on it is not offered. PCs that have it keep it: neither version offers
  a lower number. Those users remove 0.1.0 and install v0.0.27; settings and projects are still there.
- **A fault that can be repaired:** publish 0.1.1. That reaches everybody who has the installer version.
- If development in Rust went on, its next version needs a number above 0.1.0, or it will not be offered to those who have 0.1.0.
- The tag `v0.1.0` stays. A tag that others have fetched is not moved or used again.
