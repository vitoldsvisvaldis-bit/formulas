#!/usr/bin/env bash
# Golden Greens G0 inventory helper — read-only over source/environment paths.
# Does not install, modify, build, flash, reset, clean, or contact the network.
set -Eeuo pipefail
umask 077

SCRIPT_VERSION='0.2.0'
STAMP="$(date +%Y%m%d-%H%M%S)"
DEFAULT_OUT="${HOME:?HOME must be set}/GOLDEN_GREENS_G0_AUDIT-${STAMP}"
OUT="${1:-$DEFAULT_OUT}"
MAX_DEPTH="${GG_G0_MAX_DEPTH:-7}"
MAX_FILE_MIB="${GG_G0_MAX_FILE_MIB:-100}"

case "$OUT" in
  /|/home|/root|"$HOME")
    printf 'ERROR: unsafe report destination: %s\n' "$OUT" >&2
    exit 2
    ;;
esac
if [[ -e "$OUT" ]]; then
  printf 'ERROR: output already exists; refusing to overwrite: %s\n' "$OUT" >&2
  exit 2
fi
mkdir -p -- "$OUT"
chmod 700 -- "$OUT"

HOST_REPORT="$OUT/host-summary.txt"
FILE_REPORT="$OUT/candidate-files.tsv"
GIT_REPORT="$OUT/git-repositories.txt"
META_REPORT="$OUT/run-metadata.txt"
WARN_REPORT="$OUT/scan-warnings.txt"
: > "$HOST_REPORT"
: > "$FILE_REPORT"
: > "$GIT_REPORT"
: > "$META_REPORT"
: > "$WARN_REPORT"

# Keep this list narrow. Add another path only after reviewing this script.
CANDIDATES=(
  "$HOME/src"
  "$HOME/Downloads"
  "$HOME/GGCWORKINGPLACE"
  "/run/media/${USER:-unknown}/old1/GGCWORKINGPLACE"
)
ROOTS=()
for root in "${CANDIDATES[@]}"; do
  if [[ -d "$root" ]]; then
    # Resolve the existing path for duplicate suppression; do not follow links during find.
    resolved="$(realpath -e -- "$root" 2>/dev/null || printf '%s' "$root")"
    duplicate=0
    for existing in "${ROOTS[@]}"; do
      existing_resolved="$(realpath -e -- "$existing" 2>/dev/null || printf '%s' "$existing")"
      if [[ "$resolved" == "$existing_resolved" ]]; then duplicate=1; break; fi
    done
    if (( duplicate == 0 )); then ROOTS+=("$root"); fi
  else
    printf 'NOT PRESENT: %q\n' "$root" >> "$WARN_REPORT"
  fi
done

{
  printf 'Golden Greens G0 read-only inventory\n'
  printf 'Generated: %s\n' "$(date --iso-8601=seconds 2>/dev/null || date)"
  printf 'Script version: %s\n' "$SCRIPT_VERSION"
  printf 'User: %s\n' "${USER:-unknown}"
  printf 'Output: %q\n' "$OUT"
  printf 'Max depth: %s\n' "$MAX_DEPTH"
  printf 'Maximum candidate file size hashed: %s MiB\n' "$MAX_FILE_MIB"
  printf '\nRoots actually searched:\n'
  if ((${#ROOTS[@]} == 0)); then printf '(none; candidate roots missing)\n'; fi
  for root in "${ROOTS[@]}"; do printf -- '- %q\n' "$root"; done
  printf '\nScope limits: no network; no sudo; no source contents copied; no Git remotes emitted.\n'
} > "$META_REPORT"

{
  printf 'Generated: %s\n\n' "$(date --iso-8601=seconds 2>/dev/null || date)"
  printf '%s\n' '--- OS release ---'
  if [[ -r /etc/os-release ]]; then sed -n '1,20p' /etc/os-release; else printf 'not readable\n'; fi
  printf '\n%s\n' '--- Kernel / architecture ---'
  uname -a 2>&1 || true
  printf '\n%s\n' '--- Read-only tool availability ---'
  for cmd in git sha256sum find stat realpath go python3 gcc g++ arduino-cli pio avrdude make cmake ninja systemctl; do
    if command -v "$cmd" >/dev/null 2>&1; then
      printf '%-14s %s\n' "$cmd" "$(command -v "$cmd")"
    else
      printf '%-14s %s\n' "$cmd" 'not found'
    fi
  done
  printf '\n%s\n' '--- Git version ---'
  git --version 2>&1 || true
  printf '\n%s\n' '--- Go version ---'
  go version 2>&1 || true
  printf '\n%s\n' '--- Python version ---'
  python3 --version 2>&1 || true
  printf '\n%s\n' '--- Block-device summary (read-only; may show local labels) ---'
  if command -v lsblk >/dev/null 2>&1; then lsblk -o NAME,TYPE,SIZE,FSTYPE,LABEL,MOUNTPOINTS 2>&1 || true; else printf 'lsblk not found\n'; fi
} > "$HOST_REPORT"

printf 'path_escaped\tsize_bytes\tmtime_iso\tsha256\n' > "$FILE_REPORT"
for root in "${ROOTS[@]}"; do
  # Match known project-related path segments OR distinctive filenames and firmware/project files.
  while IFS= read -r -d '' file; do
    size="$(stat -c '%s' -- "$file" 2>/dev/null || printf '0')"
    mtime_epoch="$(stat -c '%Y' -- "$file" 2>/dev/null || printf '0')"
    mtime="$(date --date="@${mtime_epoch}" --iso-8601=seconds 2>/dev/null || printf 'unknown')"
    hash="$(sha256sum -- "$file" 2>/dev/null | awk '{print $1}' || printf 'HASH_ERROR')"
    # Bash %q makes tabs/newlines in paths visible rather than corrupting TSV rows.
    printf '%q\t%s\t%s\t%s\n' "$file" "$size" "$mtime" "$hash" >> "$FILE_REPORT"
  done < <(
    find "$root" -xdev -maxdepth "$MAX_DEPTH" \
      \( -type d \( -name .git -o -name node_modules -o -name .venv -o -name .cache -o -name build -o -name dist -o -name target \) -prune \) -o \
      \( -type f -size "-${MAX_FILE_MIB}M" \
        \( \
          -ipath '*golden*' -o -ipath '*green*' -o -ipath '*ggc*' -o -ipath '*cea*' \
          -o -ipath '*atmega*' -o -ipath '*arduino*' -o -ipath '*greenhouse*' \
          -o -ipath '*controller*' -o -ipath '*firmware*' -o -ipath '*fertig*' \
          -o -ipath '*growbox*' -o -ipath '*cultiv*' -o -ipath '*irrigat*' -o -ipath '*nutrient*' \
          -o -iname '*pH*' -o -iname '*tds*' -o -iname '*serial*schema*' \
          -o -iname '*.ino' -o -iname 'platformio.ini' -o -iname 'arduino-cli.yaml' \
        \) -print0 \) 2>> "$WARN_REPORT"
  )
done

# Discover repository metadata without printing remotes or source contents.
printf 'repo_path_escaped\tbranch\tcommit\tworktree_status\n' > "$GIT_REPORT"
for root in "${ROOTS[@]}"; do
  while IFS= read -r -d '' git_marker; do
    repo="$(dirname -- "$git_marker")"
    if git -C "$repo" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
      branch="$(git -C "$repo" branch --show-current 2>/dev/null || printf 'unknown')"
      commit="$(git -C "$repo" rev-parse --verify HEAD 2>/dev/null || printf 'NO_HEAD')"
      status="$(git -C "$repo" status --short --untracked-files=normal 2>/dev/null | tr '\n' ';' || printf 'STATUS_ERROR')"
      [[ -n "$status" ]] || status='CLEAN'
      printf '%q\t%q\t%q\t%q\n' "$repo" "$branch" "$commit" "$status" >> "$GIT_REPORT"
    fi
  done < <(
    find "$root" -xdev -maxdepth "$MAX_DEPTH" -name .git \( -type d -o -type f \) -prune -print0 2>> "$WARN_REPORT"
  )
done

{
  printf 'Inventory completed: %s\n' "$(date --iso-8601=seconds 2>/dev/null || date)"
  printf 'Roots searched: %s\n' "${#ROOTS[@]}"
  printf 'Candidate file records (excluding header): %s\n' "$(($(wc -l < "$FILE_REPORT") - 1))"
  printf 'Git repository records (excluding header): %s\n' "$(($(wc -l < "$GIT_REPORT") - 1))"
  printf 'Warnings recorded: %s\n' "$(wc -l < "$WARN_REPORT")"
  printf '\nThis report does not prove source authority, build correctness, hardware compatibility or physical behavior.\n'
} > "$OUT/summary.txt"

printf 'G0 inventory completed. Report directory: %s\n' "$OUT"
printf 'Review: %s\n' "$OUT/summary.txt" "$OUT/candidate-files.tsv" "$OUT/git-repositories.txt" "$OUT/scan-warnings.txt"
