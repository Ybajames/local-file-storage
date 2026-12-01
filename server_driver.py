"""
Driver program for cloud_server.py

Starts the server in a background thread, then sends raw HTTP requests
to exercise every handler (do_GET, do_PUT, do_DELETE), including
success cases and error cases. Each case prints PASS or FAIL.

Run:  python server_driver.py
"""
import http.client
import json
import threading
from http.server import ThreadingHTTPServer

import cloud_server
from cloud_server import CloudHandler, API_TOKEN

GOOD_AUTH = {"Authorization": f"Bearer {API_TOKEN}"}
BAD_AUTH = {"Authorization": "Bearer wrong-token"}


class QuietHandler(CloudHandler):
    """Same handler, but without the per-request log lines."""
    def log_message(self, format, *args):
        pass


def start_server():
    # Port 0 asks the OS for any free port
    server = ThreadingHTTPServer(("localhost", 0), QuietHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, server.server_address[1]


def send(port, method, path, headers=None, body=None):
    """Send one request and return (status, body_bytes)."""
    conn = http.client.HTTPConnection("localhost", port, timeout=5)
    conn.request(method, path, body=body, headers=headers or {})
    resp = conn.getresponse()
    data = resp.read()
    conn.close()
    return resp.status, data


results = []


def check(case_id, description, status, expected_status, extra_ok=True):
    ok = (status == expected_status) and extra_ok
    results.append(ok)
    mark = "PASS" if ok else "FAIL"
    print(f"  [{mark}] {case_id:<4} {description:<46} got {status}, expected {expected_status}")


def test_put(port):
    print("\n--- do_PUT (upload) ---")
    s, b = send(port, "PUT", "/files/hello.txt", GOOD_AUTH, b"Hello, cloud!")
    check("P1", "Upload a new file", s, 201, json.loads(b).get("size") == 13)

    s, b = send(port, "PUT", "/files/hello.txt", GOOD_AUTH, b"Hello again, cloud!")
    check("P2", "Overwrite an existing file", s, 201, json.loads(b).get("size") == 19)

    s, b = send(port, "PUT", "/files/empty.txt", GOOD_AUTH, b"")
    check("P3", "Upload an empty file", s, 201, json.loads(b).get("size") == 0)

    s, b = send(port, "PUT", "/files/my%20notes.txt", GOOD_AUTH, b"spaces ok")
    check("P4", "Upload a name with a space (URL-encoded)", s, 201,
          json.loads(b).get("uploaded") == "my notes.txt")

    s, _ = send(port, "PUT", "/files/", GOOD_AUTH, b"no name")
    check("P5", "Upload with a missing file name", s, 400)

    s, _ = send(port, "PUT", "/files/hack.txt", BAD_AUTH, b"nope")
    check("P6", "Upload with a wrong token", s, 401)


def test_get(port):
    print("\n--- do_GET (list and download) ---")
    s, b = send(port, "GET", "/files", GOOD_AUTH)
    names = sorted(f["name"] for f in json.loads(b)["files"])
    check("G1", "List all files", s, 200,
          names == ["empty.txt", "hello.txt", "my notes.txt"])

    s, b = send(port, "GET", "/files/hello.txt", GOOD_AUTH)
    check("G2", "Download an existing file", s, 200, b == b"Hello again, cloud!")

    s, b = send(port, "GET", "/files/my%20notes.txt", GOOD_AUTH)
    check("G3", "Download a URL-encoded file name", s, 200, b == b"spaces ok")

    s, _ = send(port, "GET", "/files/missing.txt", GOOD_AUTH)
    check("G4", "Download a file that does not exist", s, 404)

    s, _ = send(port, "GET", "/files")
    check("G5", "List with no Authorization header", s, 401)

    s, _ = send(port, "GET", "/files/hello.txt", BAD_AUTH)
    check("G6", "Download with a wrong token", s, 401)


def test_delete(port):
    print("\n--- do_DELETE ---")
    s, b = send(port, "DELETE", "/files/hello.txt", GOOD_AUTH)
    check("D1", "Delete an existing file", s, 200, json.loads(b).get("deleted") == "hello.txt")

    s, _ = send(port, "GET", "/files/hello.txt", GOOD_AUTH)
    check("D2", "Download after delete returns 404", s, 404)

    s, _ = send(port, "DELETE", "/files/hello.txt", GOOD_AUTH)
    check("D3", "Delete the same file twice", s, 404)

    s, _ = send(port, "DELETE", "/files/empty.txt", BAD_AUTH)
    check("D4", "Delete with a wrong token", s, 401)

    s, b = send(port, "GET", "/files", GOOD_AUTH)
    names = sorted(f["name"] for f in json.loads(b)["files"])
    check("D5", "Remaining files are correct", s, 200, names == ["empty.txt", "my notes.txt"])


def main():
    cloud_server.STORAGE.clear()  # start from a clean state
    server, port = start_server()
    print(f"Test server running on http://localhost:{port}")
    try:
        test_put(port)
        test_get(port)
        test_delete(port)
    finally:
        server.shutdown()

    passed = sum(results)
    print(f"\nSummary: {passed}/{len(results)} cases passed")


if __name__ == "__main__":
    main()
