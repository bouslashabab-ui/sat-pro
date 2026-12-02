#!/bin/bash
# daily pipeline. usage: cd site && bash tools/update.sh  (fetch step is run by the agent: fetch.py/parse_*.py)
set -e
rm -rf /tmp/prevdata && cp -r data /tmp/prevdata
python3 tools/build_data.py
python3 tools/finalize.py /tmp/prevdata >/dev/null   # names + free-flag safety first
python3 tools/gen_downloads.py
python3 tools/gen_pdf.py
python3 tools/gen_sdx.py
python3 tools/finalize.py /tmp/prevdata
