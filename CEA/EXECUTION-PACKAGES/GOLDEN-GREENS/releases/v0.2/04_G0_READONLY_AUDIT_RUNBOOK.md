# 04 — G0 Read-Only Audit Runbook

## Purpose

Collect enough evidence to find and reconcile existing Golden Greens / CEA controller / embedded firmware / Python bridge source without overwriting, building, flashing, deleting, updating, or moving project assets.

## Safety properties of the bundled script

`scripts/g0_inventory.sh` is intended to:

- inspect a bounded list of known candidate roots only;
- search matching filenames and locally discovered Git metadata within a configured depth;
- record basic host/runtime metadata and candidate file paths, size, modification time, and SHA-256 for matching files;
- record Git commit/branch/working-tree status for discovered repositories where Git is available;
- create a new report directory and write its report there.

It must not run `sudo`, install packages, use the network, change Git state, clean caches, modify repository files, flash firmware, or access GPIO/actuators. Review the script itself before executing it. Do not point it at sensitive unrelated directories.

## Run on the Arch workstation

```bash
# 1. Review the script before execution.
less /path/to/GOLDEN_GREENS_EXECUTION_PACKAGE_v0.2/scripts/g0_inventory.sh

# 2. Run as your normal account; do not use sudo.
bash /path/to/GOLDEN_GREENS_EXECUTION_PACKAGE_v0.2/scripts/g0_inventory.sh

# 3. Inspect the resulting report path printed at completion.
```

The default candidate roots are deliberately narrow:

- `$HOME/src`
- `$HOME/Downloads`
- `$HOME/GGCWORKINGPLACE` if it exists
- `/run/media/$USER/old1/GGCWORKINGPLACE` if that known archive path is mounted

If current paths differ, edit the candidate roots locally after inspecting the script. Do not broaden it to `/`, all of `$HOME`, or a complete external drive without a specific reason.

## Expected output

- `host-summary.txt`: OS/kernel/architecture, selected root availability, Git/toolchain presence, and read-only storage summary where commands exist.
- `candidate-files.tsv`: bounded matched paths with size, mtime and SHA-256.
- `git-repositories.txt`: repository root, branch, commit and short worktree status; no remote URLs are emitted.
- `run-metadata.txt`: timestamp, script version, roots searched and limitations.

## How to evaluate results

1. Find all candidate firmware projects and identify which source is most complete. Do not assume newest mtime equals authoritative.
2. Find the Python bridge/service and trace which serial schema it actually expects.
3. Compare every candidate source with source-control commit and working-tree changes.
4. Locate pin maps, wiring diagrams, exact board revision, sensor/driver datasheets and calibration records.
5. Select a candidate baseline only after source provenance, build repeatability and required behavior are reviewed.
6. Keep the report read-only evidence and separate it from modifications in a staged working copy.

## G0 acceptance checklist

- [ ] Search scope and omissions recorded.
- [ ] Candidate repository roots and revisions identified.
- [ ] Current working-tree changes preserved; no reset/clean/overwrite.
- [ ] Existing serial field order, types, units, delimiters and sample behavior captured from source/test capture.
- [ ] Exact controller/board variant and pin map identified or marked missing.
- [ ] Sensor/driver/load exact models and ratings reconciled to physical inventory.
- [ ] Site and crop data collected in templates.
- [ ] Blockers and conflicting evidence recorded.
- [ ] KNOWN-GOOD candidate selected only where evidence supports it.

## Stop conditions

Stop and preserve evidence if the report indicates multiple contradictory candidate baselines, uncommitted source changes whose purpose is unknown, unclear or conflicting pin maps, undocumented output polarity, unknown load ratings, or protocol fields whose meaning cannot be established. Do not compile/flash/connect loads simply to discover what the source might mean.
