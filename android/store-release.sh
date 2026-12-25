#!/bin/bash
# Take the newest MM Pharma build from GitHub, sign it with the key kept on this server, and put it in the store.
#   release.sh            newest build
#   release.sh app-v18    a given build
set -euo pipefail
REPO=drkathirpi/mmpharmaerp ID=uk.drkathiravan.mmpharma HOME_DIR=/opt/mmpharma-app KEYS=/root/android-keys SDK=/var/cache/android-sdk IMAGE=camapp-build-rust:1
mkdir -p "$HOME_DIR/out"; T=$(mktemp -d); trap 'rm -rf "$T"' EXIT; umask 077
curl -fsSL "https://api.github.com/repos/$REPO/releases?per_page=30" -o "$T/rel.json"
python3 - "$T" "${1:-}" <<'PY'
import json, sys
t, want = sys.argv[1:]
for r in json.load(open(t + "/rel.json")):
    a = next((a for a in r["assets"] if a["name"] == "MMPharma-unsigned.apk"), None)
    if a and (not want or r["tag_name"] == want): break
else: sys.exit("no unsigned build found " + want)
notes = "\n".join(l for l in (r["body"] or "").splitlines() if not l.startswith(("Co-Authored-By", "Claude-Session"))).strip()
open(t + "/url", "w").write(a["browser_download_url"]); open(t + "/n", "w").write(r["tag_name"].replace("app-v", ""))
open(t + "/sha", "w").write((a.get("digest") or "").replace("sha256:", "")); open(t + "/notes", "w").write(notes)
PY
N=$(cat "$T/n"); OUT="$HOME_DIR/out/MMPharma-1.$N"
[ -e "$OUT.apk" ] && { echo "1.$N is already here"; exit 0; }
curl -fsSL "$(cat "$T/url")" -o "$T/in.apk"
[ "$(sha256sum "$T/in.apk" | cut -d' ' -f1)" = "$(cat "$T/sha")" ] || { echo "download does not match GitHub's checksum"; exit 1; }
INFO=$("$SDK/build-tools/34.0.0/aapt2" dump badging "$T/in.apk")
case "$INFO" in "package: name='$ID' versionCode='$N' "*) ;; *) echo "not the app or version expected: ${INFO%%$'\n'*}"; exit 1;; esac
if [ ! -e "$KEYS/mmpharma-release.jks" ]; then   # first run only
  mkdir -p "$KEYS"; head -c 24 /dev/urandom | base64 | tr -d '/+=\n' > "$KEYS/mmpharma-release.pass"
  docker run --rm --network none -v "$KEYS:/k" "$IMAGE" sh -c 'export PATH=$JAVA_HOME/bin:$PATH; keytool -genkeypair -keystore /k/mmpharma-release.jks -storetype PKCS12 -alias mmpharma -keyalg RSA -keysize 4096 -validity 20000 -storepass:file /k/mmpharma-release.pass -dname "CN=MM Pharma" 2>/dev/null'
  chmod 600 "$KEYS"/mmpharma-release.*; echo "new signing key made"
fi
docker run --rm --network none -v "$T:/w" -v "$KEYS/mmpharma-release.jks:/k.jks:ro" -v "$KEYS/mmpharma-release.pass:/k.pass:ro" -v "$SDK:/sdk:ro" "$IMAGE" sh -c \
  'set -e; export PATH=$JAVA_HOME/bin:$PATH; B=/sdk/build-tools/34.0.0; $B/zipalign -f -p 4 /w/in.apk /w/al.apk; $B/apksigner sign --ks /k.jks --ks-key-alias mmpharma --ks-pass file:/k.pass --out /w/out.apk /w/al.apk; $B/apksigner verify /w/out.apk; echo signed'
install -m 644 "$T/notes" "$OUT.txt"; install -m 644 "$T/out.apk" "$OUT.apk"
store-publish "$OUT.apk"
