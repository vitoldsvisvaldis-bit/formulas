#!/usr/bin/env python3
"""Read-only source corpus inventory and mechanism/concept candidate extractor."""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

VERSION = "1.0.0"

ALWAYS_SKIP = {".git", ".hg", ".svn"}
GENERATED_SKIP = {
    "node_modules", ".venv", "venv", "__pycache__", ".cache",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox",
    "dist", "build", "target", "coverage", ".next", ".nuxt",
    ".angular", ".turbo",
}

TEXT_EXTS = {
    ".md", ".markdown", ".mdx", ".rst", ".txt", ".adoc", ".asciidoc",
    ".org", ".py", ".pyi", ".js", ".jsx", ".mjs", ".cjs", ".ts",
    ".tsx", ".mts", ".cts", ".json", ".jsonc", ".json5", ".yaml",
    ".yml", ".toml", ".ini", ".cfg", ".conf", ".properties", ".xml",
    ".html", ".htm", ".css", ".scss", ".sass", ".less", ".sql", ".sh",
    ".bash", ".zsh", ".fish", ".ps1", ".bat", ".cmd", ".ino", ".c",
    ".h", ".cc", ".cpp", ".hpp", ".hh", ".cs", ".java", ".kt", ".go",
    ".rs", ".lua", ".nix", ".tf", ".hcl", ".proto", ".graphql", ".gql",
    ".dockerfile", ".mk", ".service", ".target", ".desktop", ".diff",
    ".patch", ".csv", ".tsv", ".vue", ".svelte", ".ipynb", ".gradle",
    ".kts", ".swift", ".m", ".mm", ".r", ".pl", ".rb", ".php", ".ex",
    ".exs", ".erl", ".hrl", ".scala", ".clj", ".cljs", ".elm", ".dart",
    ".psd1", ".psm1", ".lock",
}
TEXT_NAMES = {
    "README", "README.md", "README.rst", "LICENSE", "LICENSE.md",
    "CHANGELOG", "CHANGELOG.md", "Makefile", "GNUmakefile", "Dockerfile",
    "Containerfile", "CMakeLists.txt", "Justfile", "justfile", "Procfile",
    "requirements.txt", "Pipfile", "Cargo.lock", "Cargo.toml", "go.mod",
    "go.sum", "package.json", "tsconfig.json", "flake.nix",
}
SECRET_NAMES = {
    ".env", "credentials.json", "secrets.json", "id_rsa", "id_ed25519",
    "known_hosts", "authorized_keys",
}
SECRET_SUFFIXES = {".pem", ".p12", ".pfx", ".key", ".keystore"}

SOURCE_EXTS = {
    ".py", ".pyi", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx", ".mts",
    ".cts", ".ino", ".c", ".h", ".cc", ".cpp", ".hpp", ".hh", ".cs",
    ".java", ".kt", ".go", ".rs", ".lua", ".nix", ".tf", ".hcl", ".sh",
    ".bash", ".ps1", ".bat", ".cmd", ".vue", ".svelte", ".swift", ".m",
    ".mm", ".r", ".pl", ".rb", ".php", ".ex", ".exs", ".erl", ".hrl",
    ".scala", ".clj", ".cljs", ".elm", ".dart",
}
DOC_EXTS = {".md", ".markdown", ".mdx", ".rst", ".txt", ".adoc", ".asciidoc", ".org"}
CONFIG_EXTS = {
    ".json", ".jsonc", ".json5", ".yaml", ".yml", ".toml", ".ini",
    ".cfg", ".conf", ".properties", ".xml", ".tf", ".hcl", ".nix",
    ".proto", ".graphql", ".gql",
}

SECRET_ASSIGNMENT = re.compile(
    r"""(?i)(\b(?:password|passwd|token|api[_-]?key|secret|client[_-]?secret|"""
    r"""private[_-]?key|access[_-]?key|authorization)\b\s*[:=]\s*)"""
    r"""(["']?)([^ \t\r\n,;}\]]+)"""
)
BEARER_RE = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+")
URL_CREDENTIALS_RE = re.compile(r"(?i)(https?://)[^/@\s]+@")

WIKILINK_RE = re.compile(r"\[\[([^\]\r\n]+)\]\]")
MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+)(?:\s+[^)]*)?\)")
JS_IMPORT_RE = re.compile(
    r"""(?:\bfrom\s*|\bimport\s*|\brequire\s*\(\s*|\bexport\s+.*?\sfrom\s*)"""
    r"""['"]([^'"]+)['"]"""
)
C_INCLUDE_RE = re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]')

SYMBOL_PATTERNS = [
    ("class", re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+([A-Za-z_$]\w*)"
    )),
    ("interface", re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?interface\s+([A-Za-z_$]\w*)"
    )),
    ("enum", re.compile(r"^\s*(?:export\s+)?enum\s+([A-Za-z_$]\w*)")),
    ("type", re.compile(r"^\s*(?:export\s+)?type\s+([A-Za-z_$]\w*)\s*=")),
    ("function", re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*([A-Za-z_$]\w*)"
    )),
    ("python_function", re.compile(
        r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)\s*\("
    )),
    ("shell_function", re.compile(
        r"^\s*(?:function\s+)?([A-Za-z_]\w*)\s*\(\s*\)\s*\{"
    )),
]

INTERFACE_PATTERNS = {
    "http_route": re.compile(
        r"@\s*(?:app|router|bp|blueprint)\.(?:route|get|post|put|patch|delete)\b"
        r"|(?:app|router)\.(?:get|post|put|patch|delete)\s*\("
        r"|@(?:Get|Post|Put|Patch|Delete|Request)Mapping\b"
        r"|add_url_rule\s*\("
    ),
    "event_command_contract": re.compile(
        r"\b(?:EventStore|EventProjection|EventBus|ServiceContract|correlation_id|"
        r"causation_id|idempotency_key|publish|subscribe|emit)\b",
        re.I,
    ),
    "persistence_schema": re.compile(
        r"\b(?:CREATE TABLE|CREATE VIRTUAL TABLE|ALTER TABLE|CREATE INDEX|"
        r"BEGIN IMMEDIATE|COMMIT|ROLLBACK|sqlite3\.connect|PRAGMA user_version)\b",
        re.I,
    ),
    "device_protocol": re.compile(
        r"\b(?:MQTT|Modbus|UART|I2C|SPI|RS-?485|Serial|ttyACM|GPIO|ADC|CRC|"
        r"telemetry|payload|frame)\b",
        re.I,
    ),
    "control_state_contract": re.compile(
        r"\b(?:FSM|StateMachine|FiniteStateMachine|transition|setpoint|"
        r"hysteresis|PID|interlock|failsafe|fail-safe)\b",
        re.I,
    ),
    "execution_boundary": re.compile(
        r"\b(?:subprocess|Popen|exec\(|spawn\(|os\.system|ToolRegistry|"
        r"allowlist|validate_command|shell\s*=\s*True)\b",
        re.I,
    ),
    "security_boundary": re.compile(
        r"\b(?:ACL|RBAC|authorization|authorize|permission|threat.model|"
        r"trust.boundary|encrypt|decrypt|sandbox)\b",
        re.I,
    ),
}

MECHANISM_RULES = {
    "control_cps": [
        ("PID", r"\bPID\b"), ("setpoint", r"\bset.?point\b"),
        ("control loop", r"control loop"), ("controller", r"\bcontroller\b"),
        ("actuator", r"\bactuator\b"), ("hysteresis", r"hysteresis"),
        ("control algorithm", r"control algorithm"),
        ("ramp limit", r"ramp.limit"), ("constraint", r"\bconstraint\b"),
        ("stability", r"\bstability\b|\boscillation\b"),
    ],
    "telemetry_protocol": [
        ("telemetry", r"\btelemetry\b"), ("sensor", r"\bsensor\b"),
        ("Modbus", r"\bmodbus\b"), ("MQTT", r"\bmqtt\b"),
        ("serial", r"\bserial\b|\bttyACM\b|\bttyUSB\b"),
        ("UART", r"\buart\b"), ("I2C", r"\bi2c\b"), ("SPI", r"\bspi\b"),
        ("CRC", r"\bCRC\b"), ("payload", r"\bpayload\b"),
        ("protocol", r"\bprotocol\b"), ("frame", r"\bframe\b"),
    ],
    "state_fsm_events": [
        ("state machine", r"state.machine|finite.state.machine"),
        ("FSM", r"\bFSM\b"), ("transition", r"\btransition\b"),
        ("event sourcing", r"event.sourc"), ("event store", r"event.store"),
        ("event bus", r"event.bus"), ("correlation_id", r"correlation_id"),
        ("causation_id", r"causation_id"), ("idempotency_key", r"idempotency_key"),
        ("command contract", r"\bCommand\b"), ("event contract", r"\bEvent\b"),
    ],
    "persistence_schema": [
        ("SQLite", r"\bsqlite\b|\bsqlite3\b"), ("PostgreSQL", r"\bpostgres(?:ql)?\b"),
        ("schema", r"\bschema\b"), ("migration", r"\bmigration\b"),
        ("transaction", r"\btransaction\b"), ("repository", r"\brepository\b"),
        ("durability", r"\bdurable\b|\bdurability\b"), ("snapshot", r"\bsnapshot\b"),
        ("replay", r"\breplay\b"), ("append-only", r"append.only"),
        ("database", r"\bdatabase\b|\bdb\(\)"),
    ],
    "knowledge_search": [
        ("knowledge", r"\bknowledge\b"), ("RAG", r"\bRAG\b"),
        ("embedding", r"\bembedding[s]?\b"), ("vector search", r"vector.search"),
        ("full text", r"full.?text|\bFTS\d?\b"), ("deduplication", r"\bdedup"),
        ("wikilink", r"wiki.?link"), ("atomic notes", r"atomic.notes?"),
        ("taxonomy", r"\btaxonomy\b"), ("indexer", r"\bindex(?:er|ing)\b"),
        ("search engine", r"search.engine"),
    ],
    "security_trust": [
        ("threat model", r"threat.model"), ("ACL", r"\bACL\b"),
        ("RBAC", r"\bRBAC\b"), ("authorization", r"\bauthoriz"),
        ("sandbox", r"\bsandbox\b"), ("trust boundary", r"trust.boundary"),
        ("encryption", r"\bencrypt(?:ion|ed)?\b"),
        ("Red List", r"red.list"), ("allowlist", r"\ballowlist\b"),
    ],
    "failure_recovery": [
        ("watchdog", r"\bwatchdog\b"), ("retry", r"\bretr(?:y|ies|ied)\b"),
        ("timeout", r"\btimeout\b"), ("recovery", r"\brecover"),
        ("rollback", r"\brollback\b"), ("fail-safe", r"fail.?safe"),
        ("degradation", r"\bdegrad"), ("circuit breaker", r"circuit.breaker"),
        ("health monitor", r"health.monitor"), ("fallback", r"\bfallback\b"),
    ],
    "ai_agents": [
        ("LLM", r"\bLLM[s]?\b"), ("model router", r"model.router"),
        ("prompt", r"\bprompt[s]?\b"), ("tool calling", r"tool.call"),
        ("agent", r"\bagent[s]?\b"), ("memory", r"\bmemory\b|\bmemories\b"),
        ("planner", r"\bplanner\b"), ("RAG", r"\bRAG\b"),
    ],
    "bio_cea": [
        ("greenhouse", r"\bgreenhouse\b"), ("fertigation", r"\bfertigation\b"),
        ("crop steering", r"crop.steer"), ("root zone", r"root.zone"),
        ("VPD", r"\bVPD\b"), ("EC", r"\bEC\b"),
        ("pH", r"\bpH\b"), ("photoperiod", r"\bphotoperiod\b"),
        ("nutrient", r"\bnutrient[s]?\b"),
    ],
    "hardware_firmware": [
        ("Arduino", r"\bArduino\b"), ("ESP32", r"\bESP32\b"),
        ("MCU", r"\bMCU\b|\bmicrocontroller\b"), ("firmware", r"\bfirmware\b"),
        ("GPIO", r"\bGPIO\b"), ("ADC", r"\bADC\b"), ("relay", r"\brelay\b"),
        ("pump", r"\bpump\b"), ("embedded", r"\bembedded\b"),
    ],
    "workflow_operations": [
        ("workflow", r"\bworkflow\b"), ("runbook", r"\brunbook\b"),
        ("procedure", r"\bprocedure\b"), ("pipeline", r"\bpipeline\b"),
        ("ingestion", r"\bingest(?:ion)?\b"), ("provisioning", r"\bprovision"),
        ("audit", r"\baudit\b"), ("verification", r"\bverif"),
        ("orchestration", r"\borchestrat"),
    ],
    "deployment_infrastructure": [
        ("Docker", r"\bdocker\b"), ("systemd", r"\bsystemd\b"),
        ("NixOS", r"\bNixOS\b"), ("deployment", r"\bdeploy(?:ment)?\b"),
        ("reverse proxy", r"reverse.proxy"), ("port topology", r"port.topology"),
        ("supervisor", r"\bsupervisor\b"), ("health endpoint", r"health.endpoint"),
    ],
}

HEADING_CONCEPT_TERMS = re.compile(
    r"\b(?:architecture|mechanism|model|state|control|protocol|interface|"
    r"contract|pipeline|algorithm|failure|security|deployment|lifecycle|"
    r"requirements?|design|decision|workflow|procedure|schema|runtime|"
    r"dataflow|topology|recovery|ingestion|integration|invariants?)\b",
    re.I,
)


def redact(text: str) -> str:
    text = BEARER_RE.sub("Bearer [REDACTED]", text)
    text = SECRET_ASSIGNMENT.sub(r"\1[REDACTED]", text)
    return text.replace("\x00", " ")[:1200]


def is_sensitive_name(path: Path) -> bool:
    name = path.name.lower()
    if name in SECRET_NAMES:
        return True
    if path.suffix.lower() in SECRET_SUFFIXES:
        return True
    if name.startswith(".env.") and name != ".env.example":
        return True
    return False


def classify(path: Path) -> tuple[str, bool]:
    name = path.name
    lower = name.lower()
    ext = path.suffix.lower()

    if lower.endswith((".test.ts", ".test.tsx", ".test.js", ".spec.ts",
                       ".spec.tsx", ".spec.js", "_test.py")) \
            or lower.startswith("test_") \
            or "/tests/" in path.as_posix().lower() \
            or "/test/" in path.as_posix().lower():
        return "test", True
    if ext in DOC_EXTS or lower.startswith(("readme", "changelog", "license")):
        return "document", True
    if ext in SOURCE_EXTS:
        return "source", True
    if ext in CONFIG_EXTS or lower in {
        "makefile", "dockerfile", "containerfile", "cmakelists.txt",
        "justfile", "requirements.txt", "pipfile", "cargo.lock",
        "go.mod", "go.sum", "flake.lock",
    }:
        return "config", True
    if lower.endswith((".lock", ".sum")):
        return "lockfile", True
    if ext in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
               ".pdf", ".zip", ".gz", ".xz", ".7z", ".exe", ".dll",
               ".so", ".a", ".o", ".bin", ".elf", ".wasm", ".sqlite",
               ".db", ".mp4", ".mp3", ".woff", ".woff2", ".ttf"}:
        return "binary_or_media", False
    return "other", False


def write_tsv(out_dir: Path, name: str, columns: list[str], rows) -> None:
    target = out_dir / name
    temp = out_dir / (name + ".tmp")
    with temp.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=columns, delimiter="\t",
            extrasaction="ignore", lineterminator="\n",
        )
        writer.writeheader()
        for row in rows:
            writer.writerow({
                key: "" if value is None else value
                for key, value in row.items()
            })
    os.replace(temp, target)


def safe_git_value(value: str) -> str:
    value = URL_CREDENTIALS_RE.sub(r"\1[REDACTED]@", value)
    return redact(value)


def inspect_git(repo: Path) -> list[dict]:
    def run(args):
        return subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True, text=True, timeout=5, check=False,
        )

    try:
        top = run(["rev-parse", "--show-toplevel"])
        if top.returncode:
            return []
        top_path = Path(top.stdout.strip()).resolve()
        log = run(["log", "-1", "--format=%H%x09%s"])
        branch = run(["branch", "--show-current"])
        status = run(["status", "--porcelain", "--untracked-files=no"])
        remotes = run(["remote", "-v"])

        commit, subject = "", ""
        if log.returncode == 0 and log.stdout.strip():
            parts = log.stdout.rstrip("\n").split("\t", 1)
            commit = parts[0]
            subject = parts[1] if len(parts) > 1 else ""

        remote_rows = []
        if remotes.returncode == 0:
            for line in remotes.stdout.splitlines():
                parts = line.split()
                if len(parts) >= 3:
                    remote_rows.append({
                        "remote_name": parts[0],
                        "remote_url": safe_git_value(parts[1]),
                        "remote_direction": parts[2].strip("()"),
                    })
        if not remote_rows:
            remote_rows.append({
                "remote_name": "", "remote_url": "", "remote_direction": ""
            })

        return [{
            "repository": str(top_path),
            "commit": commit,
            "subject": redact(subject),
            "branch": branch.stdout.strip() if branch.returncode == 0 else "",
            "tracked_worktree_dirty": bool(status.stdout.strip()),
            **remote,
        } for remote in remote_rows]
    except (OSError, subprocess.SubprocessError):
        return []


def add_symbol(rows, rel, line, kind, name, signature=""):
    rows.append({
        "source_path": rel,
        "line": line,
        "symbol_kind": kind,
        "symbol": name,
        "signature": redact(signature),
    })


def extract_python_symbols(text: str, rel: str, symbols: list, relations: list) -> bool:
    try:
        tree = ast.parse(text, filename=rel)
    except (SyntaxError, ValueError):
        return False

    def visit(body, parent=""):
        for node in body:
            if isinstance(node, ast.ClassDef):
                name = f"{parent}.{node.name}" if parent else node.name
                add_symbol(symbols, rel, node.lineno, "class", name, ast.get_source_segment(text, node) or node.name)
                visit(node.body, name)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = f"{parent}.{node.name}" if parent else node.name
                kind = "method" if parent else "function"
                try:
                    sig = f"{node.name}({ast.unparse(node.args)})"
                except Exception:
                    sig = node.name
                add_symbol(symbols, rel, node.lineno, kind, name, sig)
                visit(node.body, name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    relations.append({
                        "source_path": rel,
                        "line": node.lineno,
                        "relation_type": "import",
                        "target_raw": alias.name,
                    })
            elif isinstance(node, ast.ImportFrom):
                module = "." * node.level + (node.module or "")
                relations.append({
                    "source_path": rel,
                    "line": node.lineno,
                    "relation_type": "import",
                    "target_raw": module,
                })
    visit(tree.body)
    return True


def scan_markdown(rel, lines, sections, relations):
    headers = []
    for line_no, line in enumerate(lines, 1):
        match = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if match:
            headers.append({
                "source_path": rel,
                "line": line_no,
                "level": len(match.group(1)),
                "heading": match.group(2).strip(),
                "excerpt": "",
                "_start": line_no,
                "_end": len(lines) + 1,
                "_parents": [],
            })

        for match in WIKILINK_RE.finditer(line):
            raw = match.group(1).strip()
            destination = raw.split("|", 1)[0].strip()
            if destination:
                relations.append({
                    "source_path": rel,
                    "line": line_no,
                    "relation_type": "wikilink",
                    "target_raw": destination,
                })

        for match in MD_LINK_RE.finditer(line):
            target = match.group(1).strip()
            if target and not target.startswith("#"):
                relations.append({
                    "source_path": rel,
                    "line": line_no,
                    "relation_type": "markdown_link",
                    "target_raw": target,
                })

    stack = []
    for header in headers:
        while stack and stack[-1]["level"] >= header["level"]:
            stack[-1]["_end"] = header["_start"]
            stack.pop()
        header["_parents"] = [item["heading"] for item in stack]
        stack.append(header)

    for header in headers:
        start = header["_start"]
        end = header["_end"]
        excerpt = "\n".join(lines[start:end - 1]).strip()
        heading = header["heading"]
        section_path = " > ".join(header["_parents"] + [heading])
        section = {
            "source_path": rel,
            "line": header["line"],
            "level": header["level"],
            "section_path": section_path,
            "heading": heading,
            "concept_score": 5 * len(HEADING_CONCEPT_TERMS.findall(heading)),
            "excerpt": redact(re.sub(r"\s+", " ", excerpt)[:700]),
        }
        sections.append(section)


def resolve_relation(raw: str, source: str, relation_type: str, exact, stems) -> tuple[str, str]:
    value = raw.strip().replace("\\", "/")
    if not value:
        return "", "empty"

    if value.startswith(("http://", "https://", "mailto:", "data:")):
        return "", "external"

    value = value.split("#", 1)[0].split("?", 1)[0].strip()
    if not value:
        return "", "anchor_only"

    source_parent = posixpath.dirname(source)
    candidates = []

    def add_candidate(value: str):
        value = posixpath.normpath(value)
        if value in ("", ".") or value.startswith("../") or value.startswith("/"):
            return
        candidate_list = [value]
        if not PurePosixPath(value).suffix:
            candidate_list += [
                value + ext for ext in
                (".md", ".markdown", ".mdx", ".py", ".ts", ".tsx",
                 ".js", ".jsx", ".json", ".yaml", ".yml")
            ]
            candidate_list += [
                value + "/index" + ext for ext in (".py", ".ts", ".tsx", ".js", ".md")
            ]
        for candidate in candidate_list:
            found = exact.get(candidate.casefold(), [])
            candidates.extend(found)

    if value.startswith("./") or value.startswith("../"):
        add_candidate(posixpath.join(source_parent, value))
    else:
        add_candidate(value)
        if relation_type in {"wikilink", "markdown_link"} and "/" not in value:
            base = PurePosixPath(value).name.casefold()
            candidates.extend(stems.get(base, []))
            if base.endswith(".md"):
                candidates.extend(stems.get(base[:-3], []))

    unique = sorted(set(candidates))
    if len(unique) == 1:
        return unique[0], "resolved"
    if len(unique) > 1:
        return "", "ambiguous"
    if relation_type == "import" and not value.startswith((".", "/")):
        return "", "external_or_unresolved_import"
    return "", "unresolved"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Corpus root to inspect read-only")
    parser.add_argument("--output", required=True, help="Report directory outside corpus root")
    parser.add_argument("--max-file-mb", type=float, default=20.0,
                        help="Maximum text file size to parse (default 20 MiB)")
    parser.add_argument("--include-generated", action="store_true",
                        help="Also walk common dependency/build/cache directories")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    output = Path(args.output).resolve()
    max_bytes = int(args.max_file_mb * 1024 * 1024)

    if not root.is_dir():
        print(f"ERROR: corpus root does not exist: {root}", file=sys.stderr)
        return 2
    if root == output or root in output.parents:
        print("ERROR: output must be outside the source corpus", file=sys.stderr)
        return 2
    if max_bytes <= 0:
        print("ERROR: --max-file-mb must be greater than zero", file=sys.stderr)
        return 2

    output.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    print(f"CORPUS ROOT: {root}")
    print(f"REPORT ROOT: {output}")
    print(f"MAX TEXT FILE: {args.max_file_mb:g} MiB")
    print("MODE: READ ONLY")

    file_rows = []
    excluded_rows = []
    git_roots = set()
    scan_errors = []
    extensions = Counter()
    project_counts = defaultdict(lambda: Counter())
    total_bytes = 0
    visited = 0
    process_queue = []

    for current, dirnames, filenames in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)

        if ".git" in dirnames or ".git" in filenames:
            git_roots.add(current_path)

        kept_dirs = []
        for dirname in sorted(dirnames):
            full = current_path / dirname
            lower = dirname.lower()
            if lower in ALWAYS_SKIP:
                excluded_rows.append({
                    "path": full.relative_to(root).as_posix(),
                    "reason": "version-control-internals",
                })
            elif full.is_symlink():
                excluded_rows.append({
                    "path": full.relative_to(root).as_posix(),
                    "reason": "symlink-directory-not-followed",
                })
            elif not args.include_generated and lower in GENERATED_SKIP:
                excluded_rows.append({
                    "path": full.relative_to(root).as_posix(),
                    "reason": "generated-or-dependency-directory",
                })
            else:
                kept_dirs.append(dirname)
        dirnames[:] = kept_dirs

        for name in sorted(filenames):
            if name == ".git":
                continue
            path = current_path / name
            visited += 1
            rel = path.relative_to(root).as_posix()
            top = rel.split("/", 1)[0] if "/" in rel else "[ROOT]"

            try:
                stat = path.lstat()
            except OSError as exc:
                scan_errors.append({
                    "path": rel, "stage": "stat", "error": str(exc),
                })
                continue

            ext = path.suffix.lower() or "[none]"
            extensions[ext] += 1
            total_bytes += stat.st_size
            kind, candidate = classify(path)

            if path.is_symlink():
                file_kind, candidate, status = "symlink", False, "NOT_FOLLOWED"
            elif not path.is_file():
                file_kind, candidate, status = "special", False, "NOT_ANALYZED"
            else:
                file_kind = kind
                status = "PENDING" if candidate else "UNSUPPORTED_TEXT_FORMAT"

            sensitive = is_sensitive_name(path)
            if sensitive:
                candidate = False
                status = "SENSITIVE_FILE_NOT_OPENED"
            elif stat.st_size > max_bytes and candidate:
                candidate = False
                status = "TOO_LARGE_FOR_TEXT_ANALYSIS"

            row = {
                "path": rel,
                "project_group": top,
                "kind": file_kind,
                "extension": ext,
                "size_bytes": stat.st_size,
                "modified_ns": stat.st_mtime_ns,
                "sha256": "",
                "analysis_status": status,
            }
            file_rows.append(row)
            project_counts[top]["files"] += 1
            project_counts[top]["bytes"] += stat.st_size
            project_counts[top][file_kind] += 1

            if candidate and not sensitive:
                process_queue.append((path, row, kind))

        if visited and visited % 1000 < len(filenames):
            print(f"DISCOVERY: {visited} file entries")

    # Index all observed paths before resolving cross-file references.
    exact = defaultdict(list)
    stems = defaultdict(list)
    for row in file_rows:
        if row["kind"] in {"symlink", "special"}:
            continue
        rel = row["path"]
        exact[rel.casefold()].append(rel)
        stems[PurePosixPath(rel).stem.casefold()].append(rel)

    sections = []
    symbols = []
    raw_relations = []
    interfaces = []
    mechanisms = {}
    tests = []
    duplicates = defaultdict(list)
    analyzed = 0
    source_analyzed = 0
    docs_analyzed = 0
    large_files = [
        {"path": r["path"], "size_bytes": r["size_bytes"], "reason": r["analysis_status"]}
        for r in file_rows if r["analysis_status"] == "TOO_LARGE_FOR_TEXT_ANALYSIS"
    ]

    for path, row, kind in process_queue:
        rel = row["path"]
        try:
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            row["sha256"] = digest

            if b"\x00" in raw[:8192]:
                row["analysis_status"] = "BINARY_CONTENT_SKIPPED"
                continue

            text = raw.decode("utf-8-sig", errors="replace")
            lines = text.splitlines()
            if text.count("\ufffd") > max(10, len(text) // 100):
                row["analysis_status"] = "TEXT_WITH_ENCODING_REPLACEMENTS"
            else:
                row["analysis_status"] = "TEXT_ANALYZED"

            analyzed += 1
            duplicates[digest].append(rel)
            if kind == "source":
                source_analyzed += 1
            if kind == "document":
                docs_analyzed += 1

            if kind == "test" or re.search(r"(^|/)(test|tests)/|(\.test\.|\.spec\.|_test\.)", rel, re.I):
                tests.append({
                    "path": rel, "size_bytes": row["size_bytes"],
                    "sha256": digest,
                })

            if path.suffix.lower() in DOC_EXTS or path.name.lower().startswith("readme"):
                scan_markdown(rel, lines, sections, raw_relations)

            parsed_python = False
            if path.suffix.lower() in {".py", ".pyi"}:
                parsed_python = extract_python_symbols(text, rel, symbols, raw_relations)

            if not parsed_python:
                for line_no, line in enumerate(lines, 1):
                    for sym_kind, regex in SYMBOL_PATTERNS:
                        match = regex.match(line)
                        if match:
                            add_symbol(symbols, rel, line_no, sym_kind,
                                       match.group(1), line.strip()[:300])

                    if path.suffix.lower() not in {".py", ".pyi"}:
                        for match in JS_IMPORT_RE.finditer(line):
                            raw_relations.append({
                                "source_path": rel,
                                "line": line_no,
                                "relation_type": "import",
                                "target_raw": match.group(1),
                            })
                        match = C_INCLUDE_RE.match(line)
                        if match:
                            raw_relations.append({
                                "source_path": rel,
                                "line": line_no,
                                "relation_type": "include",
                                "target_raw": match.group(1),
                            })

            per_category = {}
            for line_no, line in enumerate(lines, 1):
                clean = line.strip()
                if not clean or clean.startswith(("//", "/*", "* ", "# ")):
                    continue

                redacted = redact(re.sub(r"\s+", " ", clean))[:300]

                for contract_kind, regex in INTERFACE_PATTERNS.items():
                    if regex.search(clean):
                        if len(interfaces) < 200000:
                            interfaces.append({
                                "source_path": rel,
                                "line": line_no,
                                "contract_kind": contract_kind,
                                "evidence": redacted,
                            })

                for category, rules in MECHANISM_RULES.items():
                    matched = [label for label, pattern in rules
                               if re.search(pattern, clean, re.I)]
                    if not matched:
                        continue
                    entry = per_category.setdefault(category, {
                        "hits": 0, "terms": set(), "evidence": [],
                    })
                    entry["hits"] += 1
                    entry["terms"].update(matched)
                    if len(entry["evidence"]) < 4:
                        entry["evidence"].append(f"L{line_no}: {redacted}")

            for category, data in per_category.items():
                score = len(data["terms"]) * 4 + min(data["hits"], 20)
                mechanisms[(rel, category)] = {
                    "source_path": rel,
                    "category": category,
                    "score": score,
                    "matching_lines": data["hits"],
                    "matched_terms": ", ".join(sorted(data["terms"], key=str.casefold)),
                    "evidence": " || ".join(data["evidence"]),
                }

        except (OSError, UnicodeError, ValueError) as exc:
            row["analysis_status"] = "READ_ERROR"
            scan_errors.append({
                "path": rel, "stage": "read-or-parse", "error": str(exc),
            })

        if analyzed and analyzed % 500 == 0:
            print(f"ANALYSIS: {analyzed} text files processed")

    # Resolve references after every candidate path has been indexed.
    relations = []
    seen_edges = set()
    for edge in raw_relations:
        target_raw = edge["target_raw"]
        resolved, status = resolve_relation(
            target_raw, edge["source_path"], edge["relation_type"], exact, stems
        )
        key = (
            edge["source_path"], edge["line"], edge["relation_type"],
            target_raw, resolved, status,
        )
        if key in seen_edges:
            continue
        seen_edges.add(key)
        relations.append({
            **edge,
            "target_resolved": resolved,
            "resolution_status": status,
        })

    # Rank headings as concept candidates, keeping file + line provenance.
    concept_candidates = sorted(
        sections,
        key=lambda item: (-item["concept_score"], item["source_path"], item["line"]),
    )
    mechanism_rows = sorted(
        mechanisms.values(),
        key=lambda item: (-item["score"], item["category"], item["source_path"]),
    )

    git_rows = []
    for repo in sorted(git_roots):
        git_rows.extend(inspect_git(repo))

    duplicates_rows = []
    for digest, paths in duplicates.items():
        if len(paths) > 1:
            duplicates_rows.append({
                "sha256": digest,
                "duplicate_count": len(paths),
                "paths": " | ".join(sorted(paths)),
            })
    duplicates_rows.sort(key=lambda row: (-row["duplicate_count"], row["sha256"]))

    project_rows = []
    for name, stats in sorted(project_counts.items()):
        project_rows.append({
            "project_group": name,
            "files_seen": stats["files"],
            "bytes_seen": stats["bytes"],
            "source_files_seen": stats["source"],
            "document_files_seen": stats["document"],
            "config_files_seen": stats["config"],
            "test_files_seen": stats["test"],
        })

    extensions_rows = [
        {"extension": ext, "file_count": count}
        for ext, count in sorted(extensions.items(), key=lambda item: (-item[1], item[0]))
    ]

    write_tsv(output, "file_inventory.tsv", [
        "path", "project_group", "kind", "extension", "size_bytes",
        "modified_ns", "sha256", "analysis_status",
    ], file_rows)
    write_tsv(output, "project_summary.tsv", [
        "project_group", "files_seen", "bytes_seen", "source_files_seen",
        "document_files_seen", "config_files_seen", "test_files_seen",
    ], project_rows)
    write_tsv(output, "extension_summary.tsv", ["extension", "file_count"], extensions_rows)
    write_tsv(output, "markdown_sections.tsv", [
        "source_path", "line", "level", "section_path", "heading",
        "concept_score", "excerpt",
    ], sections)
    write_tsv(output, "concept_candidates.tsv", [
        "source_path", "line", "level", "section_path", "heading",
        "concept_score", "excerpt",
    ], concept_candidates)
    write_tsv(output, "symbols.tsv", [
        "source_path", "line", "symbol_kind", "symbol", "signature",
    ], sorted(symbols, key=lambda row: (row["source_path"], row["line"], row["symbol"])))
    write_tsv(output, "relationships.tsv", [
        "source_path", "line", "relation_type", "target_raw",
        "target_resolved", "resolution_status",
    ], sorted(relations, key=lambda row: (row["source_path"], row["line"])))
    write_tsv(output, "interface_contracts.tsv", [
        "source_path", "line", "contract_kind", "evidence",
    ], sorted(interfaces, key=lambda row: (row["source_path"], row["line"], row["contract_kind"])))
    write_tsv(output, "mechanism_candidates.tsv", [
        "source_path", "category", "score", "matching_lines",
        "matched_terms", "evidence",
    ], mechanism_rows)
    write_tsv(output, "test_inventory.tsv", [
        "path", "size_bytes", "sha256",
    ], sorted(tests, key=lambda row: row["path"]))
    write_tsv(output, "duplicate_candidates.tsv", [
        "sha256", "duplicate_count", "paths",
    ], duplicates_rows)
    write_tsv(output, "excluded_paths.tsv", ["path", "reason"],
              sorted(excluded_rows, key=lambda row: row["path"]))
    write_tsv(output, "too_large_files.tsv", ["path", "size_bytes", "reason"], large_files)
    write_tsv(output, "scan_errors.tsv", ["path", "stage", "error"], scan_errors)
    write_tsv(output, "git_repositories.tsv", [
        "repository", "commit", "subject", "branch", "tracked_worktree_dirty",
        "remote_name", "remote_url", "remote_direction",
    ], sorted(git_rows, key=lambda row: (row["repository"], row["remote_name"])))

    summary = {
        "scanner_version": VERSION,
        "root": str(root),
        "output": str(output),
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "elapsed_seconds": round(time.monotonic() - started, 2),
        "mode": "read-only-source-analysis",
        "include_generated": args.include_generated,
        "max_file_mb": args.max_file_mb,
        "files_seen": len(file_rows),
        "total_bytes_seen": total_bytes,
        "text_files_analyzed": analyzed,
        "source_files_analyzed": source_analyzed,
        "document_files_analyzed": docs_analyzed,
        "markdown_sections_extracted": len(sections),
        "symbols_extracted": len(symbols),
        "relationships_extracted": len(relations),
        "resolved_relationships": sum(r["resolution_status"] == "resolved" for r in relations),
        "unresolved_relationships": sum(r["resolution_status"] == "unresolved" for r in relations),
        "interface_contract_candidates": len(interfaces),
        "mechanism_file_category_candidates": len(mechanism_rows),
        "test_files": len(tests),
        "duplicate_groups": len(duplicates_rows),
        "git_repositories": len({r["repository"] for r in git_rows}),
        "excluded_directories": len(excluded_rows),
        "too_large_files": len(large_files),
        "scan_errors": len(scan_errors),
        "mechanism_categories": dict(Counter(r["category"] for r in mechanism_rows)),
        "notes": [
            "Matches are candidates for human review, not confirmed architecture facts.",
            "Generated/dependency directories are skipped unless --include-generated is supplied.",
            "Secret-like files are inventoried by path only and are not opened.",
            "Original corpus files are never written by this script.",
        ],
    }
    summary_path = output / "summary.json"
    tmp_summary = output / "summary.json.tmp"
    tmp_summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp_summary, summary_path)

    report_text = f"""# Project Corpus Archaeology

**Scanner:** {VERSION}  
**Root:** `{root}`  
**Generated:** {summary["generated_at_utc"]}  
**Mode:** Read-only source analysis

## Summary

- Files seen: {len(file_rows)}
- Text files analyzed: {analyzed}
- Source files analyzed: {source_analyzed}
- Documents analyzed: {docs_analyzed}
- Markdown sections/headings: {len(sections)}
- Symbols extracted: {len(symbols)}
- Relationships extracted: {len(relations)}
- Interface/contract candidates: {len(interfaces)}
- Mechanism file/category candidates: {len(mechanism_rows)}
- Test files: {len(tests)}
- Git repositories discovered: {summary["git_repositories"]}
- Excluded directories: {len(excluded_rows)}
- Files too large for text analysis: {len(large_files)}
- Read/parse errors: {len(scan_errors)}

## Reports

- `file_inventory.tsv` — file paths, sizes, types, hashes where text was analyzed, scan status.
- `project_summary.tsv` — first-level project-group inventory.
- `extension_summary.tsv` — file types and counts.
- `markdown_sections.tsv` — headings, section hierarchy, excerpts and source lines.
- `concept_candidates.tsv` — ranked architecture/mechanism/design heading candidates.
- `symbols.tsv` — classes, functions, interfaces, types, enums and Python imports.
- `relationships.tsv` — Markdown links, wikilinks, imports and includes, with resolution status.
- `interface_contracts.tsv` — HTTP routes, events, persistence, protocols, control and execution-boundary candidates.
- `mechanism_candidates.tsv` — ranked source/file candidates with matching terms and line evidence.
- `test_inventory.tsv` — likely test source files.
- `duplicate_candidates.tsv` — repeated hashes among analyzed text files.
- `git_repositories.tsv` — repository roots, commit identity, branch and sanitized remotes.
- `excluded_paths.tsv` — skipped dependency/build/cache directories.
- `too_large_files.tsv` — large files left for targeted review.
- `scan_errors.tsv` — file access and parsing errors.
- `summary.json` — machine-readable counts and provenance.

## Interpretation rules

Automated extraction does not prove that a mechanism is correct, active, or compatible.
Promote a finding only after reading its implementation, its callers, tests and the relevant
version history. Preserve facts, inferences, hypotheses and unresolved conflicts separately.

## Recommended next pass

Review `mechanism_candidates.tsv` by category, then trace each important mechanism through
its implementation, tests, callers, configuration, interfaces and failure paths. Keep the
historical corpus read-only; canonical adaptations belong in `SERVER 0001`.
"""
    (output / "README.md").write_text(report_text, encoding="utf-8")

    print("\n===== CORPUS SCAN COMPLETE =====")
    for key in (
        "files_seen", "text_files_analyzed", "source_files_analyzed",
        "document_files_analyzed", "markdown_sections_extracted",
        "symbols_extracted", "relationships_extracted",
        "interface_contract_candidates", "mechanism_file_category_candidates",
        "test_files", "git_repositories", "excluded_directories",
        "too_large_files", "scan_errors", "elapsed_seconds",
    ):
        print(f"{key}: {summary[key]}")
    print(f"SUMMARY: {summary_path}")
    print(f"REPORT: {output / 'README.md'}")
    print("SOURCE CORPUS: UNMODIFIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
