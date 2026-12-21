"use strict";

const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

function fail(message) {
  console.error(`ASAR_INDEX: FAIL: ${message}`);
  process.exit(1);
}

async function sha256File(file) {
  const hash = crypto.createHash("sha256");
  for await (const chunk of fs.createReadStream(file)) hash.update(chunk);
  return hash.digest("hex");
}

function parseHeader(archive) {
  const fd = fs.openSync(archive, "r");
  try {
    const size = fs.fstatSync(fd).size;
    const outer = Buffer.alloc(8);
    if (fs.readSync(fd, outer, 0, 8, 0) !== 8) fail("short archive header");

    const outerPayloadSize = outer.readUInt32LE(0);
    const headerSize = outer.readUInt32LE(4);

    if (outerPayloadSize !== 4) {
      fail(`unexpected outer Pickle payload size: ${outerPayloadSize}`);
    }
    if (headerSize < 8 || headerSize > size - 8) {
      fail(`invalid header size: ${headerSize}`);
    }

    const pickle = Buffer.alloc(headerSize);
    if (fs.readSync(fd, pickle, 0, headerSize, 8) !== headerSize) {
      fail("short header Pickle");
    }

    const payloadSize = pickle.readUInt32LE(0);
    const jsonSize = pickle.readUInt32LE(4);

    if (payloadSize > pickle.length - 4 ||
        jsonSize > pickle.length - 8 ||
        jsonSize === 0) {
      fail("invalid inner Pickle bounds");
    }

    const raw = pickle.subarray(8, 8 + jsonSize).toString("utf8");
    const header = JSON.parse(raw);

    if (!header || !header.files || typeof header.files !== "object") {
      fail("header has no files tree");
    }

    return { header, headerSize, archiveSize: size };
  } finally {
    fs.closeSync(fd);
  }
}

function collectEntries(tree, prefix = "", output = []) {
  for (const [name, node] of Object.entries(tree)) {
    const entryPath = prefix ? `${prefix}/${name}` : name;

    if (node && node.files && typeof node.files === "object") {
      output.push({
        path: entryPath,
        kind: "directory",
        size: "",
        offset: "",
        unpacked: Boolean(node.unpacked),
        executable: false,
        integrity: ""
      });
      collectEntries(node.files, entryPath, output);
    } else if (node && typeof node.link === "string") {
      output.push({
        path: entryPath,
        kind: "link",
        size: "",
        offset: "",
        unpacked: Boolean(node.unpacked),
        executable: false,
        integrity: node.link
      });
    } else if (node && Number.isSafeInteger(node.size)) {
      const offset = node.offset == null ? "" : String(node.offset);
      output.push({
        path: entryPath,
        kind: "file",
        size: node.size,
        offset,
        unpacked: Boolean(node.unpacked),
        executable: Boolean(node.executable),
        integrity: node.integrity?.hash || ""
      });
    }
  }

  return output;
}

function tsv(value) {
  return String(value ?? "").replace(/[\t\r\n]/g, " ");
}

async function main() {
  const archive = path.resolve(process.argv[2] || "");
  const outDir = path.resolve(process.argv[3] || "");

  if (!process.argv[2] || !process.argv[3]) {
    fail("usage: node asar-index.js ARCHIVE OUTPUT_DIRECTORY");
  }
  if (!fs.statSync(archive).isFile()) fail("archive is not a file");

  fs.mkdirSync(outDir, { recursive: true });

  const parsed = parseHeader(archive);
  const entries = collectEntries(parsed.header.files);
  const files = entries.filter(e => e.kind === "file");
  const dirs = entries.filter(e => e.kind === "directory");
  const links = entries.filter(e => e.kind === "link");

  const extensions = new Map();
  for (const entry of files) {
    const ext = path.posix.extname(entry.path).toLowerCase() || "[none]";
    extensions.set(ext, (extensions.get(ext) || 0) + 1);
  }

  const extensionRows = [...extensions.entries()]
    .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));

  const rows = [
    "path\tkind\tsize\toffset\tunpacked\texecutable\tintegrity_or_link",
    ...entries.map(e => [
      e.path, e.kind, e.size, e.offset,
      e.unpacked, e.executable, e.integrity
    ].map(tsv).join("\t"))
  ];
  fs.writeFileSync(path.join(outDir, "entries.tsv"), rows.join("\n") + "\n");

  fs.writeFileSync(
    path.join(outDir, "archive-header.json"),
    JSON.stringify(parsed.header, null, 2) + "\n"
  );

  fs.writeFileSync(
    path.join(outDir, "extension-counts.tsv"),
    "extension\tfile_count\n" +
      extensionRows.map(([ext, count]) => `${ext}\t${count}`).join("\n") + "\n"
  );

  function score(entry) {
    const p = entry.path.toLowerCase();
    const base = path.posix.basename(p);
    if (base === "package.json") return 100;
    if (base === "main.bundle.js") return 95;
    if (/(^|\/)(readme|license|notice)(\.|$)/.test(p)) return 85;
    if (/(search|plugin|database|synchron|markdown|renderer|editor|import|export|model|service|setting)/.test(p)) return 70;
    if (p.endsWith(".map")) return 20;
    if (p.endsWith(".js") || p.endsWith(".json")) return 10;
    return 0;
  }

  const candidates = files
    .map(e => ({ ...e, score: score(e) }))
    .filter(e => e.score > 0)
    .sort((a, b) => b.score - a.score || a.path.localeCompare(b.path))
    .slice(0, 600);

  fs.writeFileSync(
    path.join(outDir, "candidate-files.tsv"),
    "score\tpath\tsize\toffset\tunpacked\n" +
      candidates.map(e => [
        e.score, e.path, e.size, e.offset, e.unpacked
      ].map(tsv).join("\t")).join("\n") + "\n"
  );

  const summary = {
    format: "Electron ASAR",
    archive,
    archive_size_bytes: parsed.archiveSize,
    header_size_bytes: parsed.headerSize,
    file_count: files.length,
    directory_count: dirs.length,
    link_count: links.length,
    unpacked_file_count: files.filter(e => e.unpacked).length,
    sha256: await sha256File(archive),
    extension_counts: extensionRows.slice(0, 50).map(([extension, count]) => ({
      extension, count
    })),
    candidate_file_count: candidates.length
  };

  fs.writeFileSync(
    path.join(outDir, "summary.json"),
    JSON.stringify(summary, null, 2) + "\n"
  );

  console.log("ASAR_INDEX: PASS");
  console.log(JSON.stringify(summary, null, 2));
  console.log(`INDEX: ${path.join(outDir, "entries.tsv")}`);
  console.log(`CANDIDATES: ${path.join(outDir, "candidate-files.tsv")}`);
}

main().catch(error => fail(error.stack || error.message));
