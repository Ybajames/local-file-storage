"""
Sample cloud storage client (standard library only).

Usage:
  python cloud_client.py upload  <local_path> [remote_name]
  python cloud_client.py list
  python cloud_client.py download <remote_name> [local_path]
  python cloud_client.py delete  <remote_name>

Configure with environment variables:
  CLOUD_URL   (default http://localhost:8000)
  CLOUD_TOKEN (default demo-token)
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


class CloudError(Exception):
    pass


class CloudClient:
    def __init__(self, base_url, token, timeout=10, retries=3):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.retries = retries

    def _request(self, method, path, data=None):
        url = f"{self.base_url}{path}"
        headers = {"Authorization": f"Bearer {self.token}"}
        if data is not None:
            headers["Content-Type"] = "application/octet-stream"

        for attempt in range(1, self.retries + 1):
            req = urllib.request.Request(url, data=data, method=method, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return resp.read(), resp.headers.get("Content-Type", "")
            except urllib.error.HTTPError as e:
                # Client errors (4xx) will not succeed on retry
                if 400 <= e.code < 500:
                    raise CloudError(f"{e.code}: {e.read().decode(errors='ignore')}")
                last_error = e
            except urllib.error.URLError as e:
                last_error = e
            wait = 2 ** (attempt - 1)
            print(f"Request failed (attempt {attempt}), retrying in {wait}s...")
            time.sleep(wait)
        raise CloudError(f"Request failed after {self.retries} attempts: {last_error}")

    @staticmethod
    def _quote(name):
        return urllib.parse.quote(name, safe="")

    def upload(self, local_path, remote_name=None):
        remote_name = remote_name or os.path.basename(local_path)
        with open(local_path, "rb") as f:
            body, _ = self._request("PUT", f"/files/{self._quote(remote_name)}", f.read())
        return json.loads(body)

    def list_files(self):
        body, _ = self._request("GET", "/files")
        return json.loads(body)["files"]

    def download(self, remote_name, local_path=None):
        local_path = local_path or remote_name
        body, _ = self._request("GET", f"/files/{self._quote(remote_name)}")
        with open(local_path, "wb") as f:
            f.write(body)
        return local_path

    def delete(self, remote_name):
        body, _ = self._request("DELETE", f"/files/{self._quote(remote_name)}")
        return json.loads(body)


def main():
    client = CloudClient(
        os.getenv("CLOUD_URL", "http://localhost:8000"),
        os.getenv("CLOUD_TOKEN", "demo-token"),
    )
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return

    cmd, rest = args[0], args[1:]
    try:
        if cmd == "upload" and rest:
            print(client.upload(*rest[:2]))
        elif cmd == "list":
            files = client.list_files()
            if not files:
                print("(no files)")
            for f in files:
                print(f"{f['name']:<30} {f['size']:>10} bytes")
        elif cmd == "download" and rest:
            print("Saved to", client.download(*rest[:2]))
        elif cmd == "delete" and rest:
            print(client.delete(rest[0]))
        else:
            print(__doc__)
    except (CloudError, OSError) as e:
        print("Error:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
