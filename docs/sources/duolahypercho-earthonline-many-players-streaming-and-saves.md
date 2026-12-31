# duolahypercho/earthonline: many players, streaming and saves

<!-- Made by lab/source-study/study.py from lab/source-study/sources. Do not edit. -->

Clear netcode with tests; re-implement the ideas.

| | |
|---|---|
| Repository | [duolahypercho/earthonline](https://github.com/duolahypercho/earthonline), commit `cef5689ffb` |
| Licence | Apache-2.0 for independent code; some folders under the Unreal EULA, map data ODbL, assets mixed (as an earlier reader recorded; not re-read here) |
| Verdict | **learn**: take the ideas, not the code |
| Read | under 1 %: 519 of 127063 KB of text, on 2026-12-31 |
| Run | no. Everything here comes from reading |

## How it is built

```mermaid
flowchart LR
  n0["Quantised input"]
  n1["Client net thread"]
  n2["Predictor"]
  n3["Shared step"]
  n4["Packet layer"]
  n5["Link conditioner"]
  n6["Handshake"]
  n7["Server tick"]
  n8["Regions"]
  n9["Interest grid"]
  n10["Delta replicator"]
  n11["Shared tile cookers"]
  n12["Protocol bots"]
  n13["Build caches"]
  n1 -->|streams| n0
  n2 -->|calls| n3
  n7 -->|calls| n3
  n1 -->|calls| n4
  n4 -->|feeds| n5
  n6 -->|feeds| n7
  n7 -->|calls| n8
  n8 -->|feeds| n9
  n9 -->|feeds| n10
  n10 -->|streams| n1
  n1 -->|feeds| n2
  n11 -->|feeds| n3
  n12 -->|checks| n7
```

- **Quantised input**: 9-byte input, all unacknowledged resent (`native/eo-net/src/wire.rs`)
- **Client net thread**: handshake, snapshots, clock, reconnect (`native/eo-net/src/client.rs`)
- **Predictor**: steps own player, rewinds and replays (`native/eo-net/src/predict.rs`)
- **Shared step**: one step function for server and client (`native/eo-net/src/game.rs`)
- **Packet layer**: sequence, ack bits, reliable ordered messages (`native/eo-net/src/conn.rs`)
- **Link conditioner**: UDP socket with delay, loss, duplicates (`native/eo-net/src/link.rs`)
- **Handshake**: padded request, cookie, world check (`native/eo-net/src/proto.rs`)
- **Server tick**: inputs, contacts, regions, snapshots at 60 Hz (`native/eo-server/src/lib.rs`)
- **Regions**: 512 m simulation cells and hand-off (`native/eo-server/src/regions.rs`)
- **Interest grid**: 64 m cells, radii, weights (`native/eo-net/src/interest.rs`)
- **Delta replicator**: baseline delta under a byte budget (`native/eo-net/src/snapshot.rs`)
- **Shared tile cookers**: collision tiles cooked once (`native/eo-server/src/tiles.rs`)
- **Protocol bots**: load test clients (`native/eo-server/src/bots.rs`)
- **Build caches**: digest-checked cooked models and structures (`native/eo-assets/src/cache.rs`)

## What we took from it

### Quantise the input first, then simulate with the quantised value

The client turns raw stick and camera values into the wire form (axes in int8 or uint8, yaw in 2*pi/65536) and steps its own player with that decoded form. The server runs the same bytes through the same step function. The lossy-link test asserts zero mm prediction error at every acknowledged input. [`wire.rs:5`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/wire.rs#L5)

- Solves: If the client predicts with raw floats and the server runs rounded ones, they drift on every tick and corrections never stop.
- Check: Walk and jump for 12 s over a lossy link; every acknowledged predicted position must equal the server's.

### Trap: streamed colliders make replay depend on worker speed

Collision tiles cooked on threads arrive when the CPU allows, so a replay faster than real time walks over ground that is not there. With a 40 ms cook, 1157 of 2400 steps were over a missing tile and replays ended 4 to 1850 m apart. Fix: before each authoritative step, make every tile within 96 m resident and wait for a late one. [`determinism.rs:305`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/tests/determinism.rs#L305)

- Solves: Server, client and rewind must see the same colliders at the same step.
- Check: Wrap the ground provider with a 40 ms sleep; compare full player state with the fast run on every step (author's numbers, test read).

### Delta snapshots against the last acknowledged one, with a priority budget

The server keeps the set each client holds after each of its last 32 snapshots and encodes only changes from the newest acknowledged one. Over budget, each skipped record adds its weight to an accumulator and keeps the client's baseline value, so far things update less often instead of packets growing. Removals and players always go. Defaults: 20 Hz and 96 kB/s per client. [`snapshot.rs:20`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/snapshot.rs#L20)

- Solves: Bandwidth stays fixed however crowded the scene is, and lost packets need no resend.
- Check: Drop every 4th snapshot and compare sets; with a 1200 byte budget and 400 moving entities, none is more than 12 snapshots stale (the repo's test).

### Insert and drop colliders on a schedule that follows the body, not the workers

Physics engines solve contacts in handle order, and handles follow insertion order. So each world inserts due tiles nearest first, then by key, at most N per step, and drops the farthest one past the drop radius. Ask for tiles 96 m beyond the 160 m load radius so they are cooked before they are due; drop past 260 m. [`world.rs:1537`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-player/src/world.rs#L1537)

- Solves: A server world and a client world with different insertion order can solve the same contact differently.
- Check: Run one world from a shared tile feed and one with its own cookers; assert equal state each step.

### Trap: a rebuilt physics world has no contact history

After a reconnect the client builds a fresh world from the server's state. On foot the replay is exact. A car in contact can differ by centimetres because contact warm-starting is not in the saved state. The test allows under 0.10 m and lets the position check correct it. [`determinism.rs:263`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/tests/determinism.rs#L263)

- Solves: You cannot expect bit equality after restoring a rigid body from pose and velocity only.
- Check: Save state every 300 steps, replay each in a fresh world, record the worst final distance.

### Priority weight and interest radii

Entities sit in 64 m cells. Radius: traffic car 250 m, walker 150 m, player 600 m, player car 400 m, plus 15 m for an entity the client already holds. Weight is (1 + min(abs(speed),20)/4) / (1 + d/25) + 0.05, d on the ground plane; players, and player cars within 60 m, get about 1000, which means must send. [`interest.rs:116`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/interest.rs#L116)

- Solves: Gives starting numbers for who is told what, and no flicker at the edge.
- Check: Move an entity back and forth across a radius and count new and remove records.

### Resend every unacknowledged input in each packet

An input is 9 bytes. Each packet carries all unacknowledged ones, up to 30 (0.5 s at 60 Hz), bit-packed as changes from the one before. The server waits 0.25 s for a gap, then stands in the last input without its tap buttons (jump, enter car). With 10% loss, 5% duplicates and 40 ms jitter the test expects no stand-ins. [`wire.rs:156`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/wire.rs#L156)

- Solves: Input loss is covered without a reliable channel and without a stall.
- Check: Count stood-in inputs on the server under a lossy link; it should be 0.

### Input token bucket against speed hacks and bursts

Each session gains one token per server tick, capped at 30, and runs one input per token, at most 12 in a tick. A client cannot run faster than real time but can catch up after a stall. [`lib.rs:246`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/src/lib.rs#L246)

- Solves: The server owns the rate of time for every player.
- Check: Send 120 inputs a second from a test client and measure its speed.

### Send a small position check; correct with the whole state

The client sends the position it got after its newest input, in millimetres. If the server differs by more than 2 mm on any axis, or the two disagree on whether the player drives, it sends its whole player state, floats bit for bit, after input k. The client restores it, replays later inputs, and only one correction id is open at a time. [`lib.rs:289`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/src/lib.rs#L289)

- Solves: Corrections are rare and cheap to detect, and exact when needed.
- Check: Shove the player 1.5 m on the server and measure replayed steps and visible jump.

### Client clock and interpolation delay formula

Sample = server tick + RTT/2 - local tick. Apply a positive error at 0.1 and a negative one at 0.02, so the clock follows the fastest path; snap over 30 ticks, leaving jitter as it is. Jitter = 0.95*old + 0.05*abs(error). Draw at now minus clamp(2*snapshot interval + 2.5*jitter + 1, 3, 30) ticks. [`client.rs:351`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/client.rs#L351)

- Solves: One lost snapshot is bridged and the delay grows only when the link needs it.
- Check: Run with 80 ms RTT and 20 ms jitter; count frames that had to extrapolate.

### Refuse a client whose world differs, in the handshake

The hello carries the protocol version, the map scale and bits for every switch that changes collision or traffic. A mismatch is denied with the server's own value, so the message can name the switches. The protocol version has a change log in the source. [`proto.rs:13`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/proto.rs#L13)

- Solves: A client with other roads would desync silently and look like a netcode bug.
- Check: Connect with one world switch flipped and read the refusal.

### One link conditioner inside the socket layer, two named profiles

A seeded wrapper around the UDP socket delays, jitters, drops and duplicates both ways, with a blackout flag. Profiles: 40 ms each way with 20 ms jitter and 2% loss; 80 ms, 40 ms, 5% loss and 1% duplicates. End-to-end tests run a real server and real clients on localhost through it. [`link.rs:49`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/link.rs#L49)

- Solves: Every protocol path is tested in CI without network tools.
- Check: Assert the link really lost snapshots, so the test means something.

### Regions that simulate only near players, with hand-off

The world is 512 m cells. A cell runs while a player is near and closes 5 s after none is within 320 m. Spawn density is scaled by the share of each player's disc inside the cell. An agent 2 m inside another running cell moves there with its id and route; the server records the largest pose change during hand-off, which must be 0. Each cell draws ids from its own block of 65536. [`regions.rs:105`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/src/regions.rs#L105)

- Solves: Traffic and crowds stay shared and continuous for several players without simulating the city.
- Check: Watch the hand-off moved distance and the opened and closed counts in the server report.

### Byte-budget tile cache, 16x larger while loading

Tile caches are capped in bytes, drop the least recently read and anything idle for 30 s. During load the budget is 16 times larger with no idle rule, until streaming settles or 600 s. Tight budgets during load took one step from 70.8 s to 164 s. The big release runs on its own thread because it frees gigabytes. [`tile_cache.rs:18`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-street/src/tile_cache.rs#L18)

- Solves: Load-time sweeps and play need very different cache sizes.
- Check: Log hits and misses per cache; time the frame at the release.

### Put every switch and source hash in the cache key

A build script scans the crate sources for command-line switches and environment variables. The disk cache key hashes those given, the source hash, data tables, input roads and scales. A switch added later is in the key without anyone listing it. Entries are written whole, renamed into place and end with a SHA-256. [`cache.rs:30`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-structures/src/cache.rs#L30)

- Solves: Stale caches after a code or option change are a classic false result.
- Check: Change one switch and see a miss; flip one byte and see a miss, not a different world.

### Hide a correction with a decaying offset, but cut on teleports

The draw offset is old position minus new position and decays as exp(-dt/0.1 s). A jump over 30 m is shown at once. State that is not in the snapshot but changes replay, such as how far a crash has folded, is stored per input and rewound too. [`predict.rs:34`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/predict.rs#L34)

- Solves: No visible snap for small errors, no slow glide across the map after fast travel.
- Check: Log the pre-smoothing jump per correction; look at a capture around one.

### Smooth other players with Hermite on x and z only

Tangents come from the snapshots on either side, so velocity does not step 20 times a second and feet do not tick. Height stays linear so a kerb does not overshoot. A jump of 40 m or an arrived flag draws at the new place. [`snapshot.rs:733`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/snapshot.rs#L733)

- Solves: Linear interpolation of walking players makes visible foot ticking.
- Check: Plot a walking player's speed per frame; it should have no steps at snapshot times.

### Stateless UDP handshake with no amplification

The request and response are padded to 1000 bytes and shorter ones are ignored. The server answers with a salt and a keyed cookie of address and salts and keeps nothing until the cookie comes back. The repo's hash is not a cryptographic MAC; use a real one. [`proto.rs:30`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/proto.rs#L30)

- Solves: Stops spoofed sources from using the server as an amplifier or filling its session table.
- Check: Send a short request and a forged cookie; no session and no reply.

### Reconnect keeps the body; then forget the replication state

A lost client keeps its player for 30 s. It returns with player id and resume key, checked against the account. The server then clears the delta history, pending inputs, checks, corrections and sent damage records, and sends the full state; the client resets its snapshot store and clock. [`lib.rs:1000`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/src/lib.rs#L1000)

- Solves: Reusing old baselines after a reconnect corrupts the client's world.
- Check: Pull the link for 3.5 s in a test; same player id, moved under 15 m, weather still right.

### Cook each collision tile once and share the shapes between player worlds

Each player has a private physics world. Tiles are cooked on a few threads, nearest first, and inserted as copies that share shapes. Unused cooked tiles are dropped after 60 s. A joining player spawns only when its tiles are ready (or after 10 s), at most two spawns a tick. [`tiles.rs:1`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/src/tiles.rs#L1)

- Solves: Memory follows the area in use, not the player count, and joins do not stall the tick.
- Check: Count cooked tiles with many bots in one place and spread out.

### Prepare the arrival of a fast travel off the render thread

The server accepts, waits half a second of ticks, then sends the arrival as a state correction. Meanwhile the client loads a new collision world round the target on a thread and swaps it in when the correction is within 3 m. If it is not ready, the normal in-place correction runs. [`net.rs:1282`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/net.rs#L1282)

- Solves: Teleports do not freeze the frame or drop the player through unloaded ground.
- Check: Time the frame of an arrival with a cold and a warm area.

### Server bench with bots in a child process

The bench starts a server, spawns scripted protocol clients in another process, warms up, then records tick time split by stage, late ticks, CPU per tick, memory, per-client kB/s (UDP headers included), deferred records, stand-ins and corrections, for 1, 16, 64 and 256 bots, to JSON. [`main.rs:394`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-server/src/main.rs#L394)

- Solves: Gives a repeatable answer to how many players fit and what breaks first.
- Check: Run it twice and compare the JSON.

### Progress-based load deadlines with a fence

Startup prefetch has three limits: 180 s with no progress, 420 s for the stage and 540 s for the whole start, under a 600 s supervisor wait. Progress means bytes, jobs done or a new source. Each turn runs at most 4 pumps or 5 ms and waits for a GPU done callback every 16 pumps. [`material_prefetch.rs:16`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/play/material_prefetch.rs#L16)

- Solves: A slow but healthy load is not killed, a stuck one is, and uploads cannot pile up.
- Check: Unit test the deadlines with fake clocks, as the repo does.

### Upload under a byte and a time budget, and free payloads as they go

Each pump stops at a byte budget or a time budget; textures split at whole rows. Each payload is freed as soon as it is sent: dropping a finished job of hundreds of MB at once caused a 15 ms stall. [`upload.rs:374`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-render/src/upload.rs#L374)

- Solves: A byte budget alone still hitches under CPU contention, and so does a big free.
- Check: Trace frame time when a large job completes.

### Trap: one bad field resets a whole settings section

Stored keys are merged over the defaults, then the section is parsed as one object; a parse error keeps the defaults for all of it, and an unreadable file gives all defaults with no message. The writer uses a temporary file and rename. This loss follows from the code; the author does not report it. Parse field by field, keep the bad file and say so. [`settings.rs:2056`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-ui/src/settings.rs#L2056)

- Solves: Players lose their settings after one schema change or hand edit.
- Check: Put a string in one numeric field and load.

### Ping without the server's tick wait

The client stamps each input packet with a 16 bit millisecond clock. The snapshot echoes the newest stamp and how long the server held it. Ping = now - echo - hold, smoothed 7/8 old, 1/8 new. [`client.rs:519`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-net/src/client.rs#L519)

- Solves: Plain echo adds up to one snapshot interval to the measured ping.
- Check: Compare with a known simulated delay.

### Keep a launch timeline that other threads can write

Each startup phase logs its duration and when it ended since process start, and the list goes into the bench report. Phases on threads overlap, and the end column shows which one the load waited for. [`startup.rs:4`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/startup.rs#L4)

- Solves: Sums of phase times mislead with parallel loading.
- Check: Read the report and find the latest end time.

### Trap: a loading screen with a silent time-out

The title flow leaves the loading screen when models are settled or after 20 s, whatever is resident. The player then stands in a part-built city with no notice. If you keep a time-out, log it and keep coarse stand-ins. [`ui.rs:3208`](https://github.com/duolahypercho/earthonline/blob/cef5689ffbb83d37b1561b716a37f2ee19c49432/native/eo-app/src/ui.rs#L3208)

- Solves: A time-out turns a stuck load into holes that look like bugs elsewhere.
- Check: Slow the disk and start a game.

## What nobody has read

- native/eo-app/src/play.rs, agents.rs, main.rs, net.rs (all but two slices), models.rs: too large for the budget; main start-up order and remote drawing unread
- native/eo-assets except cache.rs (cc0.rs, glb.rs, virtual_texture.rs, region.rs): cooking and formats, out of the net focus
- native/eo-player/src player.rs, camera.rs, character.rs, contacts; most of world.rs: movement and contact code, partly read before
- native/eo-net car_damage, weather, planet, pool, bits, auth: small helpers
- native/eo-server npc_contact.rs rest, crash_tests.rs, sys.rs, tests/structures.rs: traffic physics detail
- crash reporting: a search of parts of eo-app and eo-render found no panic hook or crash report; not all files were searched
- native/eo-app/src/play/live/*, forward_feed.rs rest: editor and diagnostics
