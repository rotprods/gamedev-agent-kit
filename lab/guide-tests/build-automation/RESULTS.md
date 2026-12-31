# Results

Run 2026-12-31 on Linux x86_64, 4 cores. Godot 4.5.stable.official.876b29033 (from the GitHub release), Git 2.43.0, git-lfs 3.8.1, Python 3.13.18.
Times vary by about 0.5 s between runs. Clone times use a local file:// server.

## godot_checks.py
```
$ python3 godot_checks.py <godot> <workdir>
version 4.5.stable.official.876b29033

## 1. exit code and error lines, by command
good               --import                   exit=0     error_lines=0
good               --check-only               exit=0     error_lines=0
good               run scene --quit-after 5   exit=0     error_lines=0
good               --export-pack              exit=0     error_lines=0
good               run pack --quit-after 5    exit=0     error_lines=0
parse error        --import                   exit=0     error_lines=2
parse error        --check-only               exit=1     error_lines=2
parse error        run scene --quit-after 5   exit=0     error_lines=2
parse error        --export-pack              exit=0     error_lines=2
parse error        run pack --quit-after 5    exit=0     error_lines=2
runtime null call  --import                   exit=0     error_lines=0
runtime null call  --check-only               exit=0     error_lines=0
runtime null call  run scene --quit-after 5   exit=0     error_lines=1
runtime null call  --export-pack              exit=0     error_lines=0
runtime null call  run pack --quit-after 5    exit=0     error_lines=1
parse error        --script (SceneTree tool)  exit=1     error_lines=2
error before quit(0) --script (SceneTree tool)  exit=hang  error_lines=1
quit(3)            --script (SceneTree tool)  exit=3     error_lines=0

## 2. import time, 120 PNG 256x256 noise images (seconds)
empty project, nothing to import                     median=4.92 exit=0 errors=0 ctex=0
cold (no .godot)                                     median=5.58 exit=0 errors=0 ctex=120
warm (nothing changed)                               median=5.04 exit=0 errors=0 ctex=120
all sources touched (new mtime, same bytes)          median=5.40 exit=0 errors=0 ctex=120
    ctex files rewritten: 0
one image changed                                    median=5.21 exit=0 errors=0 ctex=120
    ctex files rewritten: 1
cache restored at another path, new mtimes           median=5.50 exit=0 errors=0 ctex=120
    ctex files rewritten: 0
size: sources=23639040 B, .godot=23648067 B

## 3. is --export-pack reproducible?
same tree, twice:       ('6433c29b708a14b0', 23658692, 0) ('6433c29b708a14b0', 23658692, 0)
after deleting .godot:  ('6433c29b708a14b0', 23658692, 0)
same sources, other dir, no cache: ('6433c29b708a14b0', 23658692, 0)
```
## godot_blindspots.py
```
$ python3 godot_blindspots.py <godot> <workdir>
## a parse error in a script that nothing loads
--import                                             exit=0 error_lines=0
--export-pack                                        exit=0 error_lines=0
    pack written: True

## a parse error in the main script, output file deleted first
--export-pack                                        exit=0 error_lines=2
    pack written: True

## release export on a machine without export templates
--export-release, good project                       exit=1 error_lines=2

## --check-only on GOOD scripts
--import (project with an autoload G)                exit=0 error_lines=0
--check-only, script that uses the autoload          exit=1 error_lines=2
--check-only, uses a class_name, before --import     exit=1 error_lines=2
--import                                             exit=0 error_lines=0
--check-only, the same, after --import               exit=0 error_lines=0
```
## repo_clone.py
```
$ python3 repo_clone.py <workdir>
git version 2.43.0 | git-lfs/3.8.1 (GitHub; linux amd64; go 1.27.5)
8 files of 2 MB, 10 versions each: 160 MB of history
plain git, full                    .git=  160.1 MB  tree= 16.0 MB  time= 1.49 s
plain git, --depth=1               .git=   16.0 MB  tree= 16.0 MB  time= 0.20 s
plain git, --filter=blob:none      .git=   16.0 MB  tree= 16.0 MB  time= 0.21 s
  after checkout of HEAD~5         .git=   32.0 MB (old blobs fetched on demand)
  partial clone, server gone: log --oneline    exit=0
  partial clone, server gone: log --stat       exit=128
  partial clone, server gone: checkout HEAD~9  exit=128
Git LFS, full                      .git=   16.0 MB  tree= 16.0 MB  time= 0.14 s
Git LFS, GIT_LFS_SKIP_SMUDGE=1     .git=    0.0 MB  tree=  0.0 MB  time= 0.07 s
  a skipped file is 132 bytes and starts: version https://git-lfs.github.com/spec/v1
LFS server side holds 160 MB; plain server side holds 160 MB
```

## Seen in a first run, fixed in the script since
An `export_presets.cfg` without `runnable`, `include_filter`, `exclude_filter` and an options key gave 8 `ERROR` lines on
`--import` and `--export-pack` for a good project, with exit code 0. godot_checks.py takes about 2 minutes.
