# Results

Run 2026-12-31 on Linux x86_64, 4 cores. Python 3.13.18, Node 22.24.0. All data is made up by the scripts.
`run=` includes starting Node, and times vary. SIGKILL leaves the operating system running: this is not a power cut.

## sample_size.py
```
$ python3 sample_size.py
formula, 80 % power, two groups, alpha 0.05: 1534 sessions per group

## 1. one session per player: how often is the drop seen, and a false alarm raised?
n=  100 per group  seen=0.121  false_alarm=0.052  95% half-width of one rate=+-9.6 points
n=  400 per group  seen=0.289  false_alarm=0.045  95% half-width of one rate=+-4.8 points
n=  800 per group  seen=0.529  false_alarm=0.049  95% half-width of one rate=+-3.4 points
n= 1534 per group  seen=0.806  false_alarm=0.050  95% half-width of one rate=+-2.5 points
n= 3000 per group  seen=0.971  false_alarm=0.051  95% half-width of one rate=+-1.8 points

## 2. look at the running result every day, stop at the first 'significant' (no real difference)
looks= 1  false_alarm=0.050
looks= 5  false_alarm=0.137
looks=10  false_alarm=0.198
looks=30  false_alarm=0.280

## 3. several sessions per player, players differ in skill, no real difference
sessions per player= 1 players=1500 sessions=1500  false_alarm by session=0.049  by player=0.049
sessions per player= 3 players= 500 sessions=1500  false_alarm by session=0.117  by player=0.046
sessions per player=10 players= 150 sessions=1500  false_alarm by session=0.306  by player=0.052
sessions per player=30 players=  50 sessions=1500  false_alarm by session=0.539  by player=0.049
```
## events.js
```
$ node events.js <tmpdir>
node v22.24.0

## size of a batch (bytes per event)
n=   1  json= 202.0  json+gzip= 174.0  compact= 227.0  compact+gzip= 205.0
n=  20  json= 200.0  json+gzip=  33.9  compact=  22.4  compact+gzip=  22.8
n= 100  json= 200.1  json+gzip=  24.9  compact=  13.8  compact+gzip=  13.1
n=1000  json= 201.1  json+gzip=  22.5  compact=  11.8  compact+gzip=  10.3

## events on disk after SIGKILL right after event 997 of 997 written
each        signal=SIGKILL  kept=997  lost=  0  run=33 ms
each+fsync  signal=SIGKILL  kept=997  lost=  0  run=122 ms
batch10     signal=SIGKILL  kept=990  lost=  7  run=35 ms
batch100    signal=SIGKILL  kept=900  lost= 97  run=30 ms
batch500    signal=SIGKILL  kept=500  lost=497  run=28 ms
stream      signal=SIGKILL  kept=  0  lost=997  run=32 ms
```
