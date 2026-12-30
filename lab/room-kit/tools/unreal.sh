#!/bin/bash
# Unreal plugin with the core inside.
#   tools/unreal.sh stage <folder>           puts the full RoomKit/ in that folder (for example, <Project>/Plugins)
#   tools/unreal.sh build                    compiles it with the engine. Needs UE_ROOT=<folder that holds Engine/>
#   tools/unreal.sh test <Project.uproject>  runs RoomKit.GoldenReplay in the editor. The project must have the plugin
set -eu
case $(uname -s) in Darwin) HOST=Mac ;; Linux) HOST=Linux ;; *) HOST=Win64 ;; esac
K=$(cd "$(dirname "$0")/.." && pwd)
stage() {
  mkdir -p "$1"; rm -rf "$1/RoomKit"; cp -r "$K/adapters/unreal/RoomKit" "$1/"
  mkdir -p "$1/RoomKit/Source/RoomKit/Public/core"; cp "$K"/core/*.hpp "$1/RoomKit/Source/RoomKit/Public/core/"
}
native() { if command -v cygpath >/dev/null; then cygpath -w "$1"; else printf '%s' "$1"; fi; }
case ${1:-} in
  stage) stage "${2:?folder missing}"; echo "RoomKit in $2" ;;
  build)
    U=${UE_ROOT:?UE_ROOT missing}; O="$K/build/unreal"; rm -rf "$O"; stage "$O/src"
    if [[ -f "$U/Engine/Build/BatchFiles/RunUAT.bat" && -n ${OS:-} ]]; then R="$U/Engine/Build/BatchFiles/RunUAT.bat"; else R="$U/Engine/Build/BatchFiles/RunUAT.sh"; fi
    "$R" BuildPlugin "-Plugin=$(native "$O/src/RoomKit/RoomKit.uplugin")" "-Package=$(native "$O/pkg")" "-TargetPlatforms=$HOST" -Rocket ;;
  test)
    U=${UE_ROOT:?UE_ROOT missing}; J=${2:?.uproject missing}; L="$K/build/unreal_test.log"; mkdir -p "$K/build"
    for E in Win64/UnrealEditor-Cmd.exe Linux/UnrealEditor-Cmd Linux/UnrealEditor Mac/UnrealEditor-Cmd; do [[ -f "$U/Engine/Binaries/$E" ]] && break; done
    timeout 900 "$U/Engine/Binaries/$E" "$(native "$J")" -ExecCmds="Automation RunTests RoomKit; Quit" -unattended -nullrhi -nosplash -stdout > "$L" 2>&1 || true
    grep -E 'GoldenReplay' "$L" | tail -3; grep -qE 'Result=\{?Success\}?.*GoldenReplay|GoldenReplay.*Result=\{?Success' "$L" ;;
  *) sed -n 2,5p "$0"; exit 2 ;;
esac
