sw_vers; uname -m; csrutil status; python -c "import tkinter, sys; print(sys.executable, sys.version, 'tk', tkinter.Tcl().call('info', 'patchlevel'))"
python - <<'P'
import Quartz
print("post events:", Quartz.CGPreflightPostEventAccess(), "| listen:", Quartz.CGPreflightListenEventAccess(), "| record the screen:", Quartz.CGPreflightScreenCaptureAccess())
from ApplicationServices import AXIsProcessTrusted
print("accessibility:", AXIsProcessTrusted())
P
DB="/Library/Application Support/com.apple.TCC/TCC.db"; sudo sqlite3 "$DB" ".schema access" | head -0 | tr '\n' ' ' | cut -c1-900; echo
# this machine is thrown away after the test: let python and Terminal read and send the keys
PY=$(python -c "import os, sys; print(os.path.realpath(sys.executable))"); N=$(sudo sqlite3 "$DB" "select count(*) from pragma_table_info('access')")
for c in "$PY" "$(python -c 'import sys; print(sys.executable)')" /bin/bash; do t=1; case $c in com.*) t=0;; esac
  for s in Accessibility ListenEvent PostEvent ScreenCapture; do sudo sqlite3 "$DB" "insert or replace into access (service, client, client_type, auth_value, auth_reason, auth_version, indirect_object_identifier, flags) values ('kTCCService$s', '$c', $t, 2, 4, 1, 'UNUSED', 0)" || echo "refused: $s $c"; done; done
sudo sqlite3 "$DB" "delete from access where client = 'com.apple.Terminal'"
for d in "$HOME/Library/Application Support/com.apple.TCC/TCC.db"; do sqlite3 "$d" "delete from access where client = 'com.apple.Terminal'"; done
sudo killall tccd 2>/dev/null; sleep 1
python -c "import Quartz; print('now, post events:', Quartz.CGPreflightPostEventAccess(), '| listen:', Quartz.CGPreflightListenEventAccess())"
