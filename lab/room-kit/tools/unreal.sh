#!/bin/bash
# Unreal plugin with the core inside. "doctor", "build" and "test" need UE_ROOT=<folder that holds Engine/>.
#   tools/unreal.sh doctor                   says what is missing on this computer. Changes nothing
#   tools/unreal.sh stage <folder>           puts the full RoomKit/ in that folder (for example, <Project>/Plugins)
#   tools/unreal.sh build                    compiles the plugin on its own, for this system
#   tools/unreal.sh project <new folder>     makes an empty C++ project, RoomHost, with the plugin inside
#   tools/unreal.sh test <Project.uproject>  compiles the project and runs RoomKit.GoldenReplay in the editor
set -eu
unset CDPATH # with it, cd also prints the folder
K=$(cd "$(dirname "$0")/.." && pwd)
case $(uname -s) in Darwin) HOST=Mac ;; Linux) HOST=Linux ;; *) HOST=Win64 ;; esac
stop() { echo "$*" >&2; exit 1; }
stage() {
  if [[ "$1/RoomKit" -ef "$K/adapters/unreal/RoomKit" ]]; then stop "$1 holds the original plugin. Give another folder"; fi
  mkdir -p "$1"; rm -rf "$1/RoomKit"; cp -r "$K/adapters/unreal/RoomKit" "$1/"
  mkdir -p "$1/RoomKit/Source/RoomKit/Public/core"; cp "$K"/core/*.hpp "$1/RoomKit/Source/RoomKit/Public/core/"
}
native() { if command -v cygpath >/dev/null; then cygpath -w "$1"; else printf '%s' "$1"; fi; }
engine() {
  U=${UE_ROOT:?UE_ROOT missing}; B="$U/Engine/Build/BatchFiles"
  [[ -f "$U/Engine/Build/Build.version" ]] || stop "No engine in $U: Engine/Build/Build.version is missing"
  if [[ $HOST == Win64 ]]; then UAT="$B/RunUAT.bat"; UBT="$B/Build.bat"; else UAT="$B/RunUAT.sh"; UBT="$B/$HOST/Build.sh"; fi
}
editor() { # the first one that this installation has
  local e
  for e in Win64/UnrealEditor-Cmd.exe Linux/UnrealEditor-Cmd Linux/UnrealEditor Mac/UnrealEditor-Cmd Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor; do
    if [[ $e == "$HOST"/* && -f "$U/Engine/Binaries/$e" ]]; then printf '%s' "$U/Engine/Binaries/$e"; return; fi
  done
  stop "No editor in $U/Engine/Binaries/$HOST"
}
case ${1:-} in
  doctor) engine; python3 "$K/tools/unreal_doctor.py" "$U" "$HOST" ;;
  stage) stage "${2:?folder missing}"; echo "RoomKit in $2" ;;
  project)
    D=${2:?folder missing}; [[ ! -e $D ]] || stop "$D already exists. Give a new folder"
    mkdir -p "$(dirname "$D")"; cp -r "$K/adapters/unreal/RoomHost" "$D"; stage "$D/Plugins"; echo "$D/RoomHost.uproject" ;;
  build)
    engine; O="$K/build/unreal"; rm -rf "$O"; stage "$O/src"
    # Only this system: without that option, the tool also tries the other platforms of the engine.
    "$UAT" BuildPlugin "-Plugin=$(native "$O/src/RoomKit/RoomKit.uplugin")" "-Package=$(native "$O/pkg")" "-TargetPlatforms=$HOST" -Rocket ;;
  test)
    engine; J=${2:?.uproject missing}; [[ -f $J ]] || stop "No project in $J"
    command -v timeout >/dev/null || stop "Missing: timeout (on macOS it comes with coreutils)"
    J="$(cd "$(dirname "$J")" && pwd)/$(basename "$J")"; E=$(editor)
    mkdir -p "$K/build"; R=$(mktemp -d "$K/build/unreal_test.XXXXXX"); L="$R/editor.log" # a new folder: never an old report
    # With missing modules the editor asks whether to compile them, and nobody can answer.
    "$UBT" "$(basename "$J" .uproject)Editor" "$HOST" Development "-Project=$(native "$J")" -WaitMutex || stop "The project does not compile"
    code=0
    timeout -k 10 "${UE_TEST_SECONDS:-900}" "$E" "$(native "$J")" -ExecCmds="Automation RunTest RoomKit;Quit" "-ReportExportPath=$(native "$R/report")" \
      -unattended -nullrhi -nosplash -nosound -stdout > "$L" 2>&1 || code=$?
    # The report and not the log: the log writes the result in the language of the computer.
    python3 "$K/tools/unreal_report.py" "$R/report/index.json" RoomKit.GoldenReplay || stop "Exit code of the editor: $code. Log: $L" ;;
  *) sed -n 2,7p "$0"; exit 2 ;;
esac
