#!/usr/bin/env bash
# Serve library/ to the Reticulum network as a NomadNet node. Ctrl-C stops it.
# Usage: scripts/serve_library.sh ["Node name"]
# Uses .venv/bin and rnsconfig/ in this folder. Override with BIN=... and RNSCONFIG=...
# Anyone who can reach this node can read everything in library/files.
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
BIN=${BIN:-$ROOT/.venv/bin}; RNSCONFIG=${RNSCONFIG:-$ROOT/rnsconfig}; CONF=${NOMADCONFIG:-$ROOT/nomadconfig}
NAME=$(printf '%s' "${1:-Farm library}" | tr -d '\n#,"')
[ -x "$BIN/nomadnet" ] || { echo "nomadnet not found in $BIN (see INSTALL.md)"; exit 1; }
[ -f "$RNSCONFIG/config" ] || { echo "no Reticulum config in $RNSCONFIG (see INSTALL.md)"; exit 1; }
mkdir -p "$CONF/storage"
ln -sfn "$ROOT/library/pages" "$CONF/storage/pages"
ln -sfn "$ROOT/library/files" "$CONF/storage/files"
cat > "$CONF/config" <<CONF
[logging]
loglevel = 3
destination = console
[client]
enable_client = no
announce_at_start = no
[textui]
[node]
enable_node = yes
node_name = $NAME
announce_at_start = yes
announce_interval = 60
disable_propagation = yes
page_refresh_interval = 1
file_refresh_interval = 1
CONF
"$BIN/python" - "$CONF/storage/identity" <<'PY'
import os, sys, RNS
p = sys.argv[1]
i = RNS.Identity.from_file(p) if os.path.isfile(p) else RNS.Identity()
if not os.path.isfile(p): i.to_file(p)
print("node address:", RNS.Destination.hash_from_name_and_identity("nomadnetwork.node", i).hex(), flush=True)
PY
exec "$BIN/nomadnet" --daemon --console --config "$CONF" --rnsconfig "$RNSCONFIG"
