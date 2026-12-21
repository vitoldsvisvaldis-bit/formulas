from __future__ import annotations

import asyncio
import json
import mimetypes
import signal
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from library import Library

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOCKET_PATH = PROJECT_ROOT / "run" / "server.sock"
TCP_HOST = "127.0.0.1"
TCP_PORT = 8000

LIBRARY = Library(PROJECT_ROOT / "config" / "library.json")
WEB_ROOT = PROJECT_ROOT / "web"


async def write_response(
    writer: asyncio.StreamWriter,
    status: str,
    payload: dict,
) -> None:
    body = json.dumps(payload, separators=(",", ":")).encode()
    response = (
        f"HTTP/1.1 {status}\r\n"
        f"Content-Type: application/json\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"Connection: close\r\n"
        f"\r\n"
    ).encode() + body

    writer.write(response)
    await writer.drain()


async def write_static_response(
    writer: asyncio.StreamWriter,
    status: str,
    body: bytes,
    content_type: str,
) -> None:
    headers = (
        f"HTTP/1.1 {status}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        "Cache-Control: no-store\r\n"
        "X-Content-Type-Options: nosniff\r\n"
        "Referrer-Policy: no-referrer\r\n"
        "Content-Security-Policy: default-src 'self'; script-src 'self'; "
        "style-src 'self'; connect-src 'self'; img-src 'self' data:; "
        "font-src 'self' data:; object-src 'none'; base-uri 'none'; "
        "frame-ancestors 'none'\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("latin-1")
    writer.write(headers + body)
    await writer.drain()


async def serve_static(path: str, writer: asyncio.StreamWriter) -> bool:
    if path == "/":
        candidate = (WEB_ROOT / "index.html").resolve()
    elif path.startswith("/assets/"):
        candidate = (WEB_ROOT / path.lstrip("/")).resolve()
    else:
        return False

    web_root = WEB_ROOT.resolve()

    try:
        candidate.relative_to(web_root)
    except ValueError:
        await write_response(
            writer, "404 Not Found",
            {"status": "error", "error": "not_found"},
        )
        return True

    allowed_suffixes = {".css", ".js", ".svg", ".png", ".ico", ".woff2"}
    if path == "/":
        allowed = candidate.name == "index.html"
    else:
        allowed = candidate.suffix.lower() in allowed_suffixes

    if not allowed or not candidate.is_file():
        await write_response(
            writer, "404 Not Found",
            {"status": "error", "error": "not_found"},
        )
        return True

    try:
        body = candidate.read_bytes()
    except OSError:
        await write_response(
            writer, "404 Not Found",
            {"status": "error", "error": "not_found"},
        )
        return True

    content_type = mimetypes.guess_type(candidate.name)[0]
    if content_type is None:
        content_type = "application/octet-stream"
    if content_type.startswith("text/") or content_type == "application/javascript":
        content_type += "; charset=utf-8"

    await write_static_response(writer, "200 OK", body, content_type)
    return True

async def handle_client(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
) -> None:
    try:
        request_line = await asyncio.wait_for(reader.readline(), timeout=5)

        if not request_line:
            return

        parts = request_line.decode(errors="replace").strip().split(" ", 2)

        if len(parts) != 3:
            await write_response(
                writer,
                "400 Bad Request",
                {"status": "error", "error": "bad_request"},
            )
            return

        method, target, _ = parts

        while True:
            line = await asyncio.wait_for(reader.readline(), timeout=5)

            if line in (b"\r\n", b"\n", b""):
                break

        parsed_url = urlsplit(target)
        path = parsed_url.path
        query = parse_qs(parsed_url.query)

        if method != "GET":
            await write_response(
                writer,
                "405 Method Not Allowed",
                {"status": "error", "error": "method_not_allowed"},
            )
            return

        if await serve_static(path, writer):
            return

        if path == "/api/v1/library":
            documents = LIBRARY.scan()

            await write_response(
                writer,
                "200 OK",
                {
                    "service": "server-0001",
                    "status": "ok",
                    "runtime": "library",
                    "document_count": len(documents),
                    "documents": [
                        {
                            "id": document.id,
                            "source": document.source,
                            "role": document.role,
                            "path": document.path,
                            "title": document.title,
                            "doc_type": document.doc_type,
                            "status": document.status,
                            "tags": list(document.tags),
                            "headings": list(document.headings),
                            "wiki_links": list(document.wiki_links),
                            "size_bytes": document.size_bytes,
                        }
                        for document in documents
                    ],
                },
            )
            return

        if path == "/api/v1/library/search":
            search_query = query.get("q", [""])[0]
            documents = LIBRARY.scan()
            results = LIBRARY.search(documents, search_query)

            await write_response(
                writer,
                "200 OK",
                {
                    "service": "server-0001",
                    "status": "ok",
                    "runtime": "library",
                    "query": search_query,
                    "result_count": len(results),
                    "results": [
                        {
                            "id": document.id,
                            "source": document.source,
                            "role": document.role,
                            "path": document.path,
                            "title": document.title,
                            "doc_type": document.doc_type,
                            "status": document.status,
                            "tags": list(document.tags),
                        }
                        for document in results
                    ],
                },
            )
            return

        if path == "/api/v1/library/document":
            source_id = query.get("source", [None])[0]
            relative_path = query.get("path", [None])[0]

            if not source_id or not relative_path:
                await write_response(
                    writer,
                    "400 Bad Request",
                    {
                        "service": "server-0001",
                        "status": "error",
                        "error": "source_and_path_required",
                    },
                )
                return

            try:
                content = LIBRARY.read(
                    source_id,
                    relative_path,
                )
            except KeyError:
                await write_response(
                    writer,
                    "404 Not Found",
                    {
                        "service": "server-0001",
                        "status": "error",
                        "error": "unknown_source",
                    },
                )
                return
            except FileNotFoundError:
                await write_response(
                    writer,
                    "404 Not Found",
                    {
                        "service": "server-0001",
                        "status": "error",
                        "error": "document_not_found",
                    },
                )
                return
            except PermissionError:
                await write_response(
                    writer,
                    "403 Forbidden",
                    {
                        "service": "server-0001",
                        "status": "error",
                        "error": "document_not_allowed",
                    },
                )
                return

            await write_response(
                writer,
                "200 OK",
                {
                    "service": "server-0001",
                    "status": "ok",
                    "runtime": "library",
                    "source": source_id,
                    "path": relative_path,
                    "content": content,
                },
            )
            return

        if path == "/health":
            await write_response(
                writer,
                "200 OK",
                {
                    "service": "server-0001",
                    "status": "healthy",
                    "runtime": "base",
                },
            )
            return

        if path == "/":
            await write_response(
                writer,
                "200 OK",
                {
                    "service": "server-0001",
                    "status": "ok",
                    "runtime": "base",
                },
            )
            return

        await write_response(
            writer,
            "404 Not Found",
            {"status": "error", "error": "not_found"},
        )

    except Exception as exc:
        try:
            await write_response(
                writer,
                "500 Internal Server Error",
                {"status": "error", "error": type(exc).__name__},
            )
        except Exception:
            pass
    finally:
        writer.close()
        await writer.wait_closed()


async def main() -> None:
    SOCKET_PATH.parent.mkdir(parents=True, exist_ok=True)

    if SOCKET_PATH.exists():
        SOCKET_PATH.unlink()

    unix_server = await asyncio.start_unix_server(
        handle_client,
        path=str(SOCKET_PATH),
    )

    tcp_server = await asyncio.start_server(
        handle_client,
        host=TCP_HOST,
        port=TCP_PORT,
    )

    stop_event = asyncio.Event()
    loop = asyncio.get_running_loop()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, stop_event.set)
        except NotImplementedError:
            pass

    print(
        f"SERVER 0001 base runtime listening on "
        f"Unix socket {SOCKET_PATH}",
        flush=True,
    )
    print(
        f"SERVER 0001 base runtime listening on "
        f"http://{TCP_HOST}:{TCP_PORT}",
        flush=True,
    )

    async with unix_server, tcp_server:
        await stop_event.wait()

    if SOCKET_PATH.exists():
        SOCKET_PATH.unlink()

    print("SERVER 0001 base runtime stopped", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
