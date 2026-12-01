# Local File Storage

A browser interface for uploading, listing, downloading, and deleting files on a local Python HTTP server. The app uses Python 3.8 or newer, a web browser, and the Python standard library.

## Before you start

Install Python 3.8 or newer and clone this repository or download and extract its ZIP. Use the folder that contains `cloud_server.py`.

## Start on macOS

Double-click **Start File Storage.command**. Keep the Terminal window open while using the app. The launcher opens the file manager in your default browser.

To start it from Terminal, open the project folder and run:

```sh
python3 cloud_server.py --open-browser
```

## Start on Windows

Open PowerShell in the project folder and run:

```powershell
py -3 cloud_server.py --open-browser
```

If PowerShell cannot find `py`, try `python cloud_server.py --open-browser`.

## Open the file manager

If your browser does not open automatically, visit [http://localhost:8000/](http://localhost:8000/). Keep Terminal or PowerShell open while using the app. Press **Ctrl+C** there when you are ready to stop the server.

## Try the demo

1. Click **Upload file** and select the included `notes.txt`.
2. Confirm that `notes.txt` appears in the list at **13 B**.
3. Click **Download** to save a copy through the browser.
4. Click **Delete** and confirm. The list is empty again.

Files disappear when the local server stops. Uploading under an existing name replaces that file. The GUI and the optional terminal client use the same API and shared demo token.

## Run the server tests

- **macOS:** `python3 server_driver.py`
- **Windows:** `py -3 server_driver.py` or `python server_driver.py` if you use `python` to start the app.

The driver starts its own server on a free local port. The optional command-line client is `cloud_client.py`.

Based on the professor-provided *Building a Cloud Storage Client and Server in Python* sample. This version adds the browser interface and corrects server-side URL decoding of filenames.
