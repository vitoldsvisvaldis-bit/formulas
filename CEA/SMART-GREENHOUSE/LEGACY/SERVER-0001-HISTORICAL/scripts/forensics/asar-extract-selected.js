"use strict";

const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

const EXPECTED_SHA256 =
  "9b54dce7dfeca5c02d52aeb5d18c2e097bef391560b53e33c2b8f54c5a24bfe8";

const SELECTED = [
  "README.md",
  "package.json",
  "main.ts",
  "app.ts",
  "bridge.ts",
  "InteropServiceHelper.ts",
  "bridge.js.map",
  "main.bundle.js.map",
  "main-html.bundle.js.map",
  "gui/NoteSearchBar.tsx",
  "gui/NoteSearchBar.js.map",
  "gui/SearchBar/SearchBar.tsx",
  "gui/SearchBar/SearchBar.js.map",
  "gui/NoteEditor/NoteEditor.tsx",
  "gui/NoteEditor/NoteEditor.js.map",
  "gui/NoteEditor/editorCommandDeclarations.ts",
  "services/plugins/README.md",
  "services/plugins/PluginRunner.ts",
  "services/plugins/PlatformImplementation.ts",
  "services/plugins/BackOffHandler.ts",
  "integration-tests/pluginApi.spec.ts",
  "integration-tests/markdownEditor.spec.ts",
  "commands/exportNotes.ts",
  "commands/exportFolders.ts",
  "gui/WindowCommandsAndDialogs/commands/importFrom.ts"
];

function fail(message) {
  throw new Error(message);
}

function sha256(buffer) {
  return crypto.createHash("sha256").update(buffer).digest("hex");
}

async function sha256File(file) {
  const hash = crypto.createHash("sha256");
  for await (const chunk of fs.createReadStream(file)) hash.update(chunk);
  return hash.digest("hex");
}

function readExactly(fd, size, position) {
  const data = Buffer.alloc(size);
  let done = 0;

  while (done < size) {
    const count = fs.readSync(fd, data, done, size - done, position + done);
    if (count <= 0) fail("unexpected EOF while reading archive");
    done += count;
  }

  return data;
}

function parseHeader(archive) {
  const fd = fs.openSync(archive, "r");

  try {
    const stat = fs.fstatSync(fd);
    const outer = readExactly(fd, 8, 0);
    const payloadSize = outer.readUInt32LE(0);
    const headerSize = outer.readUInt32LE(4);

    if (payloadSize !== 4) fail(`unexpected outer pickle size: ${payloadSize}`);
    if (headerSize < 8 || headerSize > stat.size - 8) {
      fail(`invalid header size: ${headerSize}`);
    }

    const pickle = readExactly(fd, headerSize, 8);
    const innerPayloadSize = pickle.readUInt32LE(0);
    const jsonSize = pickle.readUInt32LE(4);

    if (innerPayloadSize > pickle.length - 4 ||
        jsonSize === 0 ||
        jsonSize > pickle.length - 8) {
      fail("invalid inner header bounds");
    }

    const header = JSON.parse(
      pickle.subarray(8, 8 + jsonSize).toString("utf8")
    );

    if (!header || !header.files) fail("missing ASAR files tree");

    return {
      header,
      archiveSize: stat.size,
      headerSize,
      dataStart: 8 + headerSize
    };
  } finally {
    fs.closeSync(fd);
  }
}

function findEntry(tree, relativePath) {
  let node = { files: tree };

  for (const component of relativePath.split("/")) {
    if (!node.files || !Object.hasOwn(node.files, component)) return null;
    node = node.files[component];
  }

  return node;
}

function safeRelativePath(value) {
  if (
    !value ||
    path.posix.isAbsolute(value) ||
    value.includes("\\") ||
    value.split("/").some(part => !part || part === "." || part === "..")
  ) {
    fail(`unsafe archive path: ${value}`);
  }
}

async function main() {
  const archive = path.resolve(process.argv[2] || "");
  const output = path.resolve(process.argv[3] || "");

  if (!process.argv[2] || !process.argv[3]) {
    fail("usage: node asar-extract-selected.js ARCHIVE OUTPUT_DIRECTORY");
  }

  const archiveHash = await sha256File(archive);
  if (archiveHash !== EXPECTED_SHA256) {
    fail(`archive hash mismatch; refusing extraction: ${archiveHash}`);
  }

  const parsed = parseHeader(archive);
  const fd = fs.openSync(archive, "r");
  const results = [];
  const errors = [];

  try {
    for (const relative of SELECTED) {
      safeRelativePath(relative);

      const entry = findEntry(parsed.header.files, relative);
      if (!entry || !Number.isSafeInteger(entry.size)) {
        errors.push(`${relative}: missing file entry`);
        continue;
      }

      if (entry.size > 20 * 1024 * 1024) {
        errors.push(`${relative}: size limit exceeded (${entry.size} bytes)`);
        continue;
      }

      let body;
      if (entry.unpacked) {
        const unpackedRoot = path.resolve(`${archive}.unpacked`);
        const source = path.resolve(unpackedRoot, ...relative.split("/"));

        if (!source.startsWith(unpackedRoot + path.sep)) {
          errors.push(`${relative}: unpacked path escaped root`);
          continue;
        }

        try {
          body = fs.readFileSync(source);
        } catch {
          errors.push(`${relative}: unpacked file not found`);
          continue;
        }
      } else {
        const offset = Number(entry.offset);
        if (!Number.isSafeInteger(offset) || offset < 0) {
          errors.push(`${relative}: invalid data offset`);
          continue;
        }

        const absolute = parsed.dataStart + offset;
        if (absolute + entry.size > parsed.archiveSize) {
          errors.push(`${relative}: data lies outside archive`);
          continue;
        }

        body = readExactly(fd, entry.size, absolute);
      }

      if (body.length !== entry.size) {
        errors.push(`${relative}: size mismatch`);
        continue;
      }

      const digest = sha256(body);
      const integrity = entry.integrity;

      if (
        integrity?.algorithm &&
        String(integrity.algorithm).toUpperCase() === "SHA256" &&
        integrity.hash &&
        digest !== integrity.hash
      ) {
        errors.push(`${relative}: ASAR entry integrity mismatch`);
        continue;
      }

      const destination = path.resolve(output, ...relative.split("/"));
      if (!destination.startsWith(output + path.sep)) {
        errors.push(`${relative}: output path escaped destination`);
        continue;
      }

      fs.mkdirSync(path.dirname(destination), { recursive: true });
      fs.writeFileSync(destination, body, { mode: 0o600 });

      results.push({
        path: relative,
        size_bytes: body.length,
        sha256: digest,
        unpacked: Boolean(entry.unpacked)
      });

      console.log(`EXTRACTED ${body.length.toString().padStart(10)}  ${relative}`);
    }
  } finally {
    fs.closeSync(fd);
  }

  fs.mkdirSync(output, { recursive: true });
  fs.writeFileSync(
    path.join(output, "extraction-manifest.json"),
    JSON.stringify({
      source_archive: archive,
      source_archive_sha256: archiveHash,
      file_count: results.length,
      files: results,
      errors
    }, null, 2) + "\n"
  );

  console.log(`\nSOURCE SHA256: ${archiveHash}`);
  console.log(`EXTRACTED: ${results.length}/${SELECTED.length}`);
  console.log(`MANIFEST: ${path.join(output, "extraction-manifest.json")}`);

  if (errors.length) {
    for (const item of errors) console.error(`ERROR ${item}`);
    process.exitCode = 2;
  } else {
    console.log("SELECTIVE EXTRACTION: PASS");
  }
}

main().catch(error => {
  console.error("ASAR_EXTRACT: FAIL:", error.stack || error.message);
  process.exit(1);
});
