#!/bin/sh
cd "$(dirname "$0")" || exit 1
exec python3 cloud_server.py --open-browser
