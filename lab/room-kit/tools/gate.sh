#!/bin/bash
# Quality gate of the core. Exit 0 = it can be merged.
#   tools/gate.sh              everything except the engine
#   UE_ROOT=... tools/gate.sh  also compiles the plugin with the real engine
#   tools/gate.sh flags        also compares the hash between compiler options (information only)
set -u
cd "$(dirname "$0")/.." || exit 2
for need in perl python3 timeout; do command -v "$need" >/dev/null || { echo "Missing: $need (on macOS, timeout comes with coreutils)"; exit 2; }; done
CXX=${CXX:-g++}; STD="-std=c++20 -Wall -Wextra -Werror"; OUT=$(mktemp -d); trap 'rm -rf "$OUT"' EXIT
# FMA is optional on x86 and always there on 64-bit ARM.
case $(uname -m) in x86_64|amd64) FMA="-mavx2 -mfma" ;; *) FMA="" ;; esac
bad=0; say() { printf '%-34s %s\n' "$1" "$2"; [[ $2 == OK* ]] || bad=1; }

# 1. Purity: the core knows no engine, clock, randomness, files or threads, and keeps no global state.
IMPURE='#include *[<"](CoreMinimal|Engine|UObject|Kismet|chrono|random|thread|mutex|atomic|fstream|iostream|cstdio|cstdlib|ctime)'
IMPURE+='|\b(rand|time|fopen|getenv|malloc|sinf?|cosf?|expf?|powf?)\(|\bnew +[A-Za-z]|\bthread_local\b'
IMPURE+='|^(static|inline) +(?!constexpr|const)[\w:<>, ]+ +\w+ *(=|;|\{)|^ +static +(?!constexpr|const)[\w:<>]+ +\w+ *(=|;|\{)'
export IMPURE
# perl and not "grep -P": the grep of macOS does not have it. Exit 0 = something impure was found.
impure() { perl -ne 'BEGIN { $re = qr/$ENV{IMPURE}/; $hit = 0 } if (/$re/) { print "$ARGV: $_"; $hit = 1 } END { $? = $hit ? 0 : 1 }' "$@"; }
if impure core/*.hpp; then say purity FAIL; else say purity OK; fi
blind=""
while IFS= read -r l; do printf '%s\n' "$l" | impure >/dev/null || blind+=" [$l]"; done <<'E1'
#include "CoreMinimal.h"
#include <chrono>
int q() { return rand(); }
float q(float a) { return std::sin(a); }
static int g_count = 0;
inline int g_count = 0;
inline std::vector<int> g_list;
    static int calls = 0;
int* q() { return new int(3); }
E1
[[ -z $blind ]] && say "purity can fail" OK || say "purity can fail" "FAIL:$blind"

# 2. Normal tests, and with the sanitizers for memory and undefined behaviour.
timeout 120 $CXX $STD -O2 -o "$OUT/t" tests/tests.cpp && timeout 30 "$OUT/t" && say tests OK || say tests FAIL
[[ $bad == 0 ]] || { echo "The base is red: bugs added on purpose would prove nothing."; exit 1; }
# Some systems hang on any program built with the address sanitizer (seen with Apple clang 17 on macOS 26.5).
SAN=undefined; echo 'int main() { return 0; }' > "$OUT/empty.cpp"
if timeout 60 $CXX -fsanitize=address -o "$OUT/e" "$OUT/empty.cpp" 2>/dev/null && timeout 10 "$OUT/e"; then SAN=address,undefined
else echo "Address sanitizer: NOT RUN (an empty program fails or hangs with it here)"; fi
timeout 170 $CXX $STD -O1 -g -fsanitize=$SAN -fno-sanitize-recover=all -o "$OUT/s" tests/tests.cpp \
  && timeout 120 "$OUT/s" >/dev/null && say "sanitizers ($SAN)" OK || say "sanitizers ($SAN)" FAIL

# 3. Bugs added on purpose: if one survives, the tests do not protect what we think.
N=$(grep -oE 'MUTANT [!=]= [0-9]+' core/room.hpp | grep -oE '[0-9]+$' | sort -un)
for m in $N; do
  timeout 120 $CXX -std=c++20 -O1 -DMUTANT="$m" -o "$OUT/m" tests/tests.cpp || { say "added bug $m" "FAIL (does not compile)"; continue; }
  if r=$(timeout 30 "$OUT/m"); then say "added bug $m" "FAIL (survives)"
  else say "added bug $m" "OK caught by $(grep -oE '\[[A-Za-z]+\]' <<<"$r" | head -1)"; fi
done

# 4. Unreal adapter against a simulated API (tests/ue_shim). It does not replace compiling with the engine.
bash tools/unreal.sh stage "$OUT/p" >/dev/null; M="$OUT/p/RoomKit/Source/RoomKit"
AD="-std=c++20 -Wall -Wextra -Wshadow -Wundef -Werror -Wno-unused-parameter"
adapter() { # compiler, output, options...
  local c=$1 o=$2; shift 2
  timeout 170 $c $AD "$@" -I "$M/Public" -I tests/ue_shim -include "$M/Private/RoomKitPCH.h" -o "$o" tests/adapter_tests.cpp "$M"/Private/*.cpp
}
adapter "$CXX" "$OUT/a" -O1 -ffp-contract=off && timeout 30 "$OUT/a" && say "adapter (simulated API)" OK || say "adapter (simulated API)" FAIL
CPP="$M/Private/RoomSubsystem.cpp"; HPP="$M/Public/RoomSubsystem.h"
structure() {
  python3 -m json.tool "$OUT/p/RoomKit/RoomKit.uplugin" >/dev/null && [[ $(grep '#include' "$HPP" | tail -1) == *generated.h* ]] \
    && [[ $(grep -m1 '#include' "$CPP") == *RoomSubsystem.h* ]] && grep -q 'FPSemanticsMode.Precise' "$M/RoomKit.Build.cs" && grep -q 'PrivatePCHHeaderFile' "$M/RoomKit.Build.cs"
}
structure && say "plugin structure" OK || say "plugin structure" FAIL
broken() { # name, file, text, change
  cp "$2" "$OUT/good"; python3 - "$2" "$3" "$4" <<'PY' || { say "broken adapter: $1" "FAIL (change not applied)"; return; }
import sys
f, a, b = sys.argv[1:]; s = open(f, encoding="utf-8").read()
if a not in s: sys.exit(1)
open(f, "w", encoding="utf-8").write(s.replace(a, b, 1))
PY
  if ! adapter "$CXX" "$OUT/m" -O1 -ffp-contract=off 2>/dev/null; then say "broken adapter: $1" "OK does not compile"
  elif r=$(timeout 30 "$OUT/m"); then say "broken adapter: $1" "FAIL (survives)"
  else say "broken adapter: $1" "OK caught by $(grep -oE '\[[A-Za-z]+\]' <<<"$r" | head -1)"; fi
  cp "$OUT/good" "$2"
}
broken "repeated press" "$CPP" 'PendingInput.interact = false;' ''
broken "no interpolation" "$CPP" 'PreviousState = CurrentState;' ''
broken "mirrored room" "$CPP" '-Y * 100.f' 'Y * 100.f'
broken "no Super::Tick" "$CPP" 'Super::Tick(DeltaTime);' ''
broken "runs in the editor" "$CPP" 'WorldType == EWorldType::PIE' 'WorldType == EWorldType::Editor'
broken "wrong signature" "$HPP" 'virtual TStatId GetStatId() const override;' 'virtual TStatId GetStatId() override;'
broken "engine macro check" "$M/Public/core/layout.hpp" 'findIssues(const' 'check(const'

# Unreal joins the .cpp files of a module in one. Two names that are fine apart can clash there.
for f in "$M"/Private/*.cpp; do echo "#include \"$f\""; done > "$OUT/joined.cpp"
timeout 170 "$CXX" $AD -O1 -I "$M/Public" -I tests/ue_shim -include "$M/Private/RoomKitPCH.h" -c -o "$OUT/joined.o" "$OUT/joined.cpp" \
  && say "adapter in one file" OK || say "adapter in one file" FAIL
code=0; bash tests/unreal_script.sh "$OUT/script" || code=$?
case $code in 0) say "unreal.sh (false engine)" OK ;; 3) echo "unreal.sh (false engine): NOT RUN on this system" ;; *) say "unreal.sh (false engine)" FAIL ;; esac

# 5. Clang, which Unreal uses on Linux, Mac and consoles. FMA is allowed on purpose: the hash must not change.
if [[ -n ${CLANG:-} ]] || CLANG=$(command -v clang++); then
  adapter "$CLANG" "$OUT/ac" -O2 $FMA && timeout 30 "$OUT/ac" && say "adapter with Clang and FMA" OK || say "adapter with Clang and FMA" FAIL
else echo "Clang: NOT RUN (set CLANG=...)"; fi

# 6. Real engine.
if [[ -n ${UE_ROOT:-} ]]; then bash tools/unreal.sh build && say "plugin in Unreal" OK || say "plugin in Unreal" FAIL
else echo "Real Unreal: NOT RUN (set UE_ROOT)"; fi

# 7. Information only: does the compiler change the result?
if [[ ${1:-} == flags ]]; then
  echo "--- hash after 7200 steps"
  while read -r f; do timeout 120 $CXX -std=c++20 $f -o "$OUT/h" tests/tests.cpp && printf '%s  %s\n' "$(timeout 20 "$OUT/h" h)" "$f"; done <<E
-O0
-O2
-O3
-O2 $FMA
-O2 $FMA -ffp-contract=off
-O2 $FMA -ffast-math
E
fi
exit $bad
