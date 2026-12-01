# Local File Storage

A browser interface for uploading, listing, downloading, and deleting files on a local Python HTTP server. The app uses Python 3.8 or newer, a web browser, and the Python standard library.

## Start on macOS

Unzip the project and double-click **Start File Storage.command**. Keep the Terminal window open while using the app. The launcher opens the file manager in your default browser.

If you prefer to start it yourself, open Terminal in the extracted folder and run:

```sh
python3 cloud_server.py --open-browser
```

You can also visit http://localhost:8000/ after starting the server. Press Ctrl+C in the server's Terminal window to stop it.

## Try the demo

1. Click **Upload file** and select the included `notes.txt`.
2. Confirm that `notes.txt` appears in the list at **13 B**.
3. Click **Download** to save a copy through the browser.
4. Click **Delete** and confirm. The list is empty again.

Files disappear when the local server stops. Uploading under an existing name replaces that file. The GUI and the optional terminal client use the same API and shared demo token.

## Run the server tests

```sh
python3 server_driver.py
```

The driver starts its own server on a free local port. The optional command-line client is `cloud_client.py`.

Based on the professor-provided *Building a Cloud Storage Client and Server in Python* sample. This version adds the browser interface and corrects server-side URL decoding of filenames.
