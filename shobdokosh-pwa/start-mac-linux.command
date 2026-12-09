#!/bin/bash
cd "$(dirname "$0")"
( sleep 1; open http://localhost:8081 2>/dev/null || xdg-open http://localhost:8081 2>/dev/null ) &
python3 start-server.py
