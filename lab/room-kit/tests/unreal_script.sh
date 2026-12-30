#!/bin/bash
# Tests tools/unreal.sh with a FALSE engine: small programs with the names and options of the real one.
# It compiles nothing. Usage: unreal_script.sh [empty folder]. Exit 0 = passed, 3 = not run on this system
set -u
K=$(cd "$(dirname "$0")/.." && pwd); W=${1:-$(mktemp -d)}; mkdir -p "$W"
case $(uname -s) in Darwin) H=Mac ;; Linux) H=Linux ;; *) echo "UNREAL SCRIPT: NOT RUN (only macOS and Linux)"; exit 3 ;; esac
cp -r "$K/tools" "$K/adapters" "$K/core" "$W/"; S="$W/tools/unreal.sh"
export UE_ROOT="$W/an engine" FALSE_DIR="$W" MODE=good UE_TEST_SECONDS=3
B="$UE_ROOT/Engine/Build"; X="$UE_ROOT/Engine/Binaries/$H"; mkdir -p "$B/BatchFiles/$H" "$X"
echo '{"MajorVersion": 5, "MinorVersion": 8, "PatchVersion": 0}' > "$B/Build.version"
cat > "$B/BatchFiles/RunUAT.sh" <<'F'
#!/bin/bash
printf '%s\n' "$@" > "$FALSE_DIR/uat"
F
cat > "$B/BatchFiles/$H/Build.sh" <<'F'
#!/bin/bash
printf '%s\n' "$@" > "$FALSE_DIR/ubt"
[[ $MODE != nocompile ]]
F
cat > "$X/UnrealEditor-Cmd" <<'F'
#!/bin/bash
printf '%s\n' "$@" > "$FALSE_DIR/editor"
for a in "$@"; do [[ $a == -ReportExportPath=* ]] && R=${a#*=}; done
report() { # passed, failed, tests. The real file also starts with a byte order mark
  mkdir -p "$R"
  printf '\xef\xbb\xbf{"succeeded":%s,"succeededWithWarnings":0,"failed":%s,"notRun":0,"inProcess":0,"tests":[%s]}' "$@" > "$R/index.json"
}
one() { printf '{"fullTestPath":"RoomKit.GoldenReplay","state":"%s"}' "$1"; }
case $MODE in
  good|nocompile) echo 'Test Completed. Result={Éxito} Name={GoldenReplay} Path={RoomKit.GoldenReplay}'; report 1 0 "$(one Success)" ;;
  fails) echo 'Test Completed. Result={Success} Name={GoldenReplay}'; report 0 1 "$(one Fail)" ;;
  empty) report 0 0 "" ;;
  crash) echo 'Test Completed. Result={Success} Name={GoldenReplay}'; exit 139 ;;
  hangs) exec sleep 60 ;;
  stubborn) trap '' TERM; for i in 1 2 3 4 5 6; do sleep 5; done; report 1 0 "$(one Success)" ;;
esac
F
chmod +x "$B/BatchFiles/RunUAT.sh" "$B/BatchFiles/$H/Build.sh" "$X/UnrealEditor-Cmd"

bad=0; n=0
want() { # name, expected exit (0 or 1), command...
  local name=$1 e=$2 got=0; shift 2; n=$((n + 1)); "$@" > "$W/out" 2>&1 || got=1
  [[ $got == "$e" ]] || { bad=1; echo "FAIL [$name]"; tail -5 "$W/out"; }
}
P="$W/a project"; J="$P/RoomHost.uproject"
want "project" 0 bash "$S" project "$P"
want "project does not overwrite" 1 bash "$S" project "$P"
want "project turns the plugin on" 0 python3 -c 'import json,sys; assert json.load(open(sys.argv[1]))["Plugins"][0]["Name"] == "RoomKit"' "$J"
want "project has the core" 0 test -f "$P/Plugins/RoomKit/Source/RoomKit/Public/core/room.hpp"
want "build" 0 bash "$S" build
want "build is only for this system" 0 grep -qx -- "-TargetPlatforms=$H" "$W/uat"
want "test, with a log in Spanish" 0 bash "$S" test "$J"
want "test compiles the editor target" 0 grep -qx RoomHostEditor "$W/ubt"
want "test uses the whole path" 0 grep -qxF "$J" "$W/editor"
says() { MODE=$1 bash "$S" test "$J" 2>&1 | grep -qF -- "$2"; } # the reason, and not only that it fails
for m in fails empty crash hangs stubborn nocompile; do want "test, $m" 1 env MODE=$m bash "$S" test "$J"; done # also: no old report is used
want "hangs is stopped by the time limit" 0 says hangs "Exit code of the editor: 124"
want "nocompile says so" 0 says nocompile "The project does not compile"
want "stage does not delete the original" 1 bash "$S" stage "$W/adapters/unreal"
want "the original is still there" 0 test -f "$W/adapters/unreal/RoomKit/RoomKit.uplugin"
want "CDPATH does no harm" 0 bash -c 'cd "$1" && CDPATH=. bash tools/unreal.sh stage "$1/staged"' _ "$W"
want "missing project" 1 bash "$S" test "$W/none.uproject"
want "missing engine" 1 env UE_ROOT="$W/none" bash "$S" build
mv "$X/UnrealEditor-Cmd" "$W/moved"
want "no editor" 1 bash "$S" test "$J"
if [[ $H == Mac ]]; then
  mkdir -p "$X/UnrealEditor.app/Contents/MacOS"; mv "$W/moved" "$X/UnrealEditor.app/Contents/MacOS/UnrealEditor"
  want "editor inside the app" 0 bash "$S" test "$J"
fi
echo '{"MajorVersion": 5, "MinorVersion": 4, "PatchVersion": 4}' > "$B/Build.version"
want "doctor sees an old engine" 0 bash -c 'bash "$1" doctor | grep -q "MISSING Unreal 5.4.4"' _ "$S"
# False Xcode: the doctor of a Mac, on any system
mkdir -p "$W/bin" "$UE_ROOT/Engine/Config/Apple"
printf '#!/bin/bash\n[[ $1 != -version ]] || echo "Xcode $XCODE"\n' > "$W/bin/xcodebuild"
printf '#!/bin/bash\necho /X\n' > "$W/bin/xcode-select"; cp "$W/bin/xcode-select" "$W/bin/sw_vers"; cp "$W/bin/xcode-select" "$W/bin/xcrun"
chmod +x "$W/bin/"*
printf '{\n  // comment\n  "MinVersion": "26.0.0", "MaxVersion": "26.9.0"\n}' > "$UE_ROOT/Engine/Config/Apple/Apple_SDK.json"
xcode() { XCODE=$1 PATH="$W/bin:$PATH" python3 "$W/tools/unreal_doctor.py" "$UE_ROOT" Mac | grep -q "^$2 *Xcode $1"; }
want "doctor takes Xcode 26.0" 0 xcode 26.0 ok
want "doctor rejects Xcode 27.0" 0 xcode 27.0 MISSING
echo "UNREAL SCRIPT $n $([[ $bad == 0 ]] && echo OK || echo FAILED)"
exit $bad
