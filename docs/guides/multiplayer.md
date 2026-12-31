# Several players in one world

For players who share one world in real time: who decides, what travels over the network, and how one agent tests it alone.
It does not cover ranking or running servers.

**How far to trust it.** All of it is **read**: seen in the source or text of
[Earth Online](https://github.com/duolahypercho/earthonline) or
[awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills). We ran none of it.
**Reported** marks an author's own measurement, **our sum** a calculation of ours, **idea** something nobody tried.
Parts of Earth Online are under the Unreal Engine licence: take the method and write your own code.
Unmarked numbers are Earth Online's: a start, not a law.

## Decide first

| Question | Choice |
|---|---|
| Who decides positions, health and score? | A server, if cheating matters. A player who decides their own can lie (idea) |
| Does your own character react at once? | Then the client predicts: steps 2 and 4 |
| Tick rate? | Here: 60 simulation steps and 20 snapshots a second |
| What must a player never learn? | List it now. It must never leave the server (step 8) |
| One area or a large world? | A large one needs interest (step 5) and regions (step 9) |

**Short of time:** the server decides, the bad link of step 11 is built first, then steps 1 to 4 and 7.

## 1. The server owns state and time

1. The server runs the only true simulation, with a fixed step. Clients send inputs, not positions.
2. Keep the rules apart from drawing, so server and client call the same step function
   ([Keep the rules out of the engine](game-rules-in-cpp.md)).
3. Give each session one token per server tick, at most 30. One input costs one token, at most 12 inputs in one tick. A
   client cannot run faster than real time, but it can catch up after a stall.

**Check:** a test client sends 120 inputs a second to a 60 Hz server. Its speed must be normal.

## 2. Make both sides simulate the same way

**Round the input first.** Turn stick and camera into the wire form (axes in 8 bits, yaw in steps of 2π/65536), decode it,
and step the local player with the **decoded** value. If the client uses raw floats and the server rounded ones, they drift
and corrections never stop.

**Check:** walk and jump for 12 s over a lossy link. Each acknowledged predicted position equals the server's.

| Trap | What you see | Do |
|---|---|---|
| Colliders cooked on threads arrive when the CPU allows | A fast replay walks over ground that is not there | Before each server step, every tile within 96 m is resident; wait if not |
| Two worlds insert colliders in another order | The same contact is solved differently | Insert nearest first, then by key, at most N a step |
| A car body goes to sleep | The sleep timer cannot be restored: mismatch | Never let cars sleep |
| Maths differs by a bit between platforms | Rare corrections | The source uses 64 bits for tyres; one software function is safer (idea) |

Its author reports: with a 40 ms tile cook, 1157 of 2400 steps were over a missing tile; replays ended 4 to 1850 m apart.

**Check:** wrap the ground loader in a 40 ms sleep and compare the full player state with a fast run, step by step.

## 3. Send input so that loss does not matter

- Each packet carries all inputs not yet acknowledged, up to 30 (0.5 s at 60 Hz). Earth Online uses 9 bytes an input and
  packs the changes from the one before. No reliable channel, no stall.
- The server waits 0.25 s for a gap. Then it repeats the last input **without** its one-shot buttons (jump, enter car).

**Check:** with 10 % loss, 5 % duplicates and 40 ms jitter, count the stand-in inputs. The source's test expects 0.

## 4. Predict, then correct

1. The client steps its own player at once and keeps the inputs not yet acknowledged.
2. With its newest input it sends the position it got, in millimetres.
3. If the server differs by more than 2 mm on an axis, or the two disagree on whether the player drives, the server sends the
   whole player state after input `k`, floats bit for bit. Only one correction is open at a time.
4. The client restores that state and replays the inputs after `k`.
5. Hide the jump in the drawing only:

```text
on correction:  offset = old_drawn_position - new_position
each frame:     offset = offset * exp(-dt / 0.1);  drawn = simulated_position + offset
dt: seconds. Positions and offset: metres. A correction over 30 m is shown at once (offset = 0).
Our sum: 5 % of the error is left after 0.3 s.
```

Store per input any other state that changes the replay (how bent a car is), and rewind it too.

**Trap:** a physics world rebuilt from pose and velocity has no contact history. On foot the replay is exact. A car in
contact can differ by centimetres (the source's test allows 0.10 m). Do not demand equal bits there.

**Check:** push the player 1.5 m on the server. Log replayed steps and the jump before smoothing, and look at a capture.

## 5. Snapshots under a byte budget

A snapshot is the server's picture of the world for one client.

1. Keep what each client holds after each of its last 32 snapshots (our sum: 1.6 s at 20 Hz).
2. Send only what changed since the newest **acknowledged** one. A lost packet needs no resend. When no kept one is
   acknowledged, send every entity as new, under the same budget.
3. Over budget, a skipped record adds its weight to a counter and waits. Far things update less often; packets do not grow.
4. Removals and players always go.

The default budget is 96 kB/s for each client. Our sum: 4800 bytes a snapshot, over one network packet, so plan the split;
64 clients are about 49 Mbit/s out of the server.

**Interest: who is told what.** Put entities in 64 m cells. Radius: walker 150 m, traffic car 250 m, player car 400 m,
player 600 m. For an entity the client already holds, add 15 m, so it does not flicker.

```text
weight = (1 + min(speed, 20) / 4) / (1 + d / 25) + 0.05
speed: m/s without its sign. d: metres from the client on the ground plane.
Players, and player cars within 60 m: about 1000 (must go).
```

**Check:** drop every 4th snapshot: both sides hold the same set. With 1200 bytes and 400 moving entities, the source's
test allows no entity more than 12 snapshots old. Move one across a radius and count "new" and "removed".

## 6. Draw the others slightly in the past

```text
sample = server_tick + rtt / 2 - local_tick         all in ticks; rtt = round trip time
error  = sample - offset                            offset: your estimate of server_tick - local_tick
offset = offset + (error > 0 ? 0.1 : 0.02) * error  if |error| > 30: offset = sample, and leave jitter as it is
jitter = 0.95 * jitter + 0.05 * |error|
delay  = clamp(2 * snapshot_interval + 2.5 * jitter + 1, 3, 30)     snapshot_interval in ticks
draw the others at time: local_tick + offset - delay
```

Our sum: at 60 ticks and 20 snapshots, with no jitter, the delay is 7 ticks (117 ms). It bridges one lost snapshot.

- Between snapshots, for other players use a Hermite curve (a curve that keeps the speed continuous) on the horizontal axes,
  with tangents from the snapshots on both sides. Keep height linear, so a kerb does not overshoot. Straight lines make feet
  tick.

**Check:** at 80 ms round trip and 20 ms jitter, count frames that had to guess forward. A walking player's speed has no steps.

## 7. Joining, leaving, coming back

| Moment | Rule |
|---|---|
| Hello | Send protocol version, map scale and one bit for each switch that changes collision or traffic. Refuse a mismatch and send the server's value, so the message can name the switch |
| Spawn | Only when the tiles there are ready, or after 10 s. At most two spawns a tick |
| Link lost | Keep the body 30 s. Return needs player id and resume key, checked against the account |
| Return | Clear delta history, waiting inputs and corrections. Send the full state; the client resets its store and clock |

The source's login is for development only.

**Check:** flip one world switch and read the refusal. Cut the link for 3.5 s: same player id, no ghost body.

## 8. Cheating and secrets

| Risk | Rule | Check |
|---|---|---|
| Hidden cards, fog of war, private stock | Remove them **before** building the message. Hiding in the renderer is not hiding | Search one client's received bytes for a hidden value |
| Bad or hostile messages | Check type, range, size and ownership | [Play a game with an agent](play-a-game-with-an-agent.md), step 8 |
| Two joins take the last slot | Count reservations, expire them, one-use join ticket; apply a match result once | Join two at once |
| A lost reply repeats a reward or a save | Player and request id return the stored result; write receipt, grant and balance in one transaction, server time | Send it twice; fail the balance write and see the rollback |

## 9. A large world: simulate near players only

- Cut the world into 512 m cells. A cell runs while a player is near. It closes 5 s after none is within 320 m.
- Scale spawn density by the share of each player's circle that lies in the cell.
- An agent 2 m inside another running cell moves there with its id and route. Record the largest pose change at hand-over: it
  must be 0. Each cell takes ids from its own block of 65536.

**Check:** a server report shows cells opened and closed and the hand-over distance.
Streaming: [Large worlds](large-worlds.md).

## 10. Engine traps

**Godot 4**

- `set_multiplayer_authority` on a player also changes every child `MultiplayerSynchronizer`. Server health and score then
  never reach clients, and nothing is printed. Use two: one for position, owned by the player, and one for health and score,
  set back to peer 1 **after** that call. Set authority and `replication_config` in `_enter_tree`, not `_ready`.

**Roblox**

- A handler that waits lets the next message from the same player start. Claim the cooldown before the first wait, and spend
  money before any wait or store call. The source's example of a token bucket: 6 tokens, 3 a second.
- If loading saved data fails, never save in that session: defaults would overwrite progress. `BindToClose` has 30 s. Since
  2026-11-11 the Player is destroyed 5 s after `PlayerRemoving` (the source's dates): read all values before the first wait.
  A failed write may still have happened: writing the whole state again is safe, repeating an increment is not.

**Unreal 5**

- Add the input mapping context in `PawnClientRestart` or the PlayerController. In `BeginPlay` the pawn may not be possessed
  yet: input is then dead on clients and after respawn.

## 11. Test it alone

**Build the bad link first.** Wrap the socket in your own code: seeded delay, jitter, loss, duplicates and a blackout switch,
both ways. Then a real server and real clients on localhost run under it in automatic tests, with no network tools.

| Profile | Each way | Jitter | Loss | Duplicates |
|---|---|---|---|---|
| fair | 40 ms | 20 ms | 2 % | 0 |
| bad | 80 ms | 40 ms | 5 % | 1 % |

Assert that snapshots really were lost, or the test means nothing.

**Two instances, no screen (Godot, the idea holds anywhere):**

1. Take host or join from the arguments after `--`.
2. Start the server with `timeout 20`, wait 2 s, start the client with `timeout 15`.
3. Search both logs for `SCRIPT ERROR` and `ERROR`, and for both handshake lines.
4. Change a server-owned value on each side. The client's log must show the server's value. A wrong authority prints no error.
5. Report three separate results: static check, handshake, synced play.

**Many players.** Run scripted clients in another process, 1, 16, 64 and 256 of them. Log tick time, late ticks, memory,
kB/s per client and corrections. Run it twice and compare.

Seeded double replay, firing bots and hostile messages:
[Play a game with an agent](play-a-game-with-an-agent.md), step 8. Two windows on one machine with no bad link hide every
latency fault. Say what was not tested: a real internet path, another platform, a person's feel for the controls.

[Sources, one by one](../sources/README.md)
