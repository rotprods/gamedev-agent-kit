# Telemetry and crash reports you can trust

What to record, how to keep it through a crash, what privacy law asks, and how many players a number needs.

**How far to trust it.** **Measured**: our scripts on made-up data ([results](https://github.com/rotprods/gamedev-agent-kit/blob/main/lab/guide-tests/telemetry-and-crashes/RESULTS.md), Python 3.13,
Node 22). **Computed**: arithmetic. The rest is **read**. No real game, crash server or player was used. This is not legal advice.
## Order of work
1. Write the questions first ("where do players quit level 2?"). Fix the event form and give it a version.
2. Decide consent and retention before the first event leaves a machine.
3. Send crash reports, then funnels, then heat maps. Test the pipeline with planted events and a planted crash.
## Events
| Field | Why |
|---|---|
| `event`, `schema` | name and form version |
| `event_id`, or `session_id` + `seq` | drop duplicates after a resend; a gap in `seq` shows loss |
| `ts` | client time; let the server add its own receive time |
| `build` | version and commit |
| `level`, `x`, `y`, `z` | only where a map needs them |
- A small set is enough: session start and end, level start and end, death, checkpoint, quit, error.
- Never put names, chat, e-mail, file paths with user names, or free text in an event.
- [CloudEvents](https://github.com/cloudevents/spec) asks that source plus id be unique. A resend keeps the same id.
## Size and sending (measured)
| Bytes per event | 1 event | 100 events | 1000 events |
|---|---|---|---|
| JSON lines | 202 | 200 | 201 |
| JSON + gzip | 174 | 25 | 23 |
| Hand-made compact | 227 | 14 | 12 |
| Compact + gzip | 205 | 13 | 10 |
- Batch and gzip first. A custom binary form saved only 12 bytes more per event at batch 100.
- A batch of one gains little: 202 to 174 bytes.
- The events were made up, with random coordinates. Measure your own.
- In a browser, `sendBeacon` queues at most 64 KiB. Send when the page becomes hidden, not on unload.
## Lose no events in a crash (measured)

A process killed itself after writing event 997.
| Policy | Lost | Note |
|---|---|---|
| `write` each event | 0 | cheapest safe choice here |
| `write` + `fsync` each | 0 | whole run 3.7 to 4.8 times longer |
| Buffer of 10 / 100 / 500 | 7 / 97 / 497 | you lose what is still in your buffer |
| Node write stream, no yield to the event loop | 997 | the queue never ran |
- A killed process keeps what reached the operating system. A power cut needs `fsync`.
- Write to a local file first. Send at the next start. Delete only after the server says yes.
- The interesting events are the last ones. Do not buffer errors.
- Godot release builds flush `print` only at exit or crash. `printerr` and `push_error` flush at once.
## Crash reports
- A stripped release gives addresses, not names. Keep the symbol files of **every** shipped build.
- Match them by module id, not by file name. [Breakpad](https://github.com/google/breakpad) symbol files carry it in the `MODULE` line.
- A minidump holds threads, stacks and loaded modules. The server turns it into a stack trace with the symbols.
- [Crashpad](https://github.com/chromium/crashpad) writes reports from a separate process (not on iOS).
- [sentry-native](https://github.com/getsentry/sentry-native): call close at shutdown, so queued events are sent.
  They do not run for crashes on macOS with Crashpad, or for Windows fast-fail crashes. Do not rely on them to scrub data.
- Godot writes crashes to `user://logs/`. Official binaries have no debug symbols: the stack needs your own build.
- **Check:** ship a hidden "crash now" command. Confirm the report arrives with function names and the right version.
## Privacy

From the GDPR, as summarised in [stuhlmeier/gdpr](https://github.com/stuhlmeier/gdpr). This is a summary, not the law.
Before you ship, read the official text or ask a lawyer.

| Rule | What it means for a game |
|---|---|
| Personal data includes indirect identifiers | a random player id or device id can count |
| A lawful basis is needed (Art. 6) | consent is one; a legitimate interest must not override the player's rights, more so for a child |
| Consent (Art. 7) | you can prove it; refusing is possible; withdrawing is as easy as giving |
| Children (Art. 8) | for consent to an online service offered to a child: under 16 a parent or guardian consents; states may lower the age to 13 |
| Purpose and minimum (Art. 5, 25) | collect what you named, delete it on time, private by default |
| Breach (Art. 33) | tell the authority within 72 hours unless risk is unlikely |
- Sending nothing before consent is the simple safe design. Test it with a network capture.
- sentry-native can require consent. **This is off by default**, so turn it on.
  Without consent, events are then dropped. With `cache_keep` or `http_retry` they are written to disk.
  `http_retry` sends them after consent. Turn it on only if you told the player.
- A web SDK may store an id in a cookie by default (PostHog does). A memory-only setting exists.
- Other laws (COPPA, store rules for children's games) were not read.
## How many players make a number trustworthy (measured, simulated)

A completion rate falls from 60 % to 55 %. Test at 5 %, one session per player.

| Sessions per group | Drop detected | 95 % error of one rate |
|---|---|---|
| 100 | 12 % | ±9.6 points |
| 400 | 29 % | ±4.8 |
| 800 | 53 % | ±3.4 |
| 1534 | 81 % | ±2.5 |
| 3000 | 97 % | ±1.8 |
- Plan about 1,500 per group for this case (80 % power, two-sided 5 % test). Halving the change to find needs about 4 times more (computed).
- Looking daily and stopping at the first "significant" gave false alarms of 14 % at 5 looks and 28 % at 30. Fix the size first.
- **Count players, not sessions.** With 10 sessions per player, a session-level test raised 31 % false alarms. With 30, 54 %.
- One share per player, then compare players: about 5 %. Our simulated players differed a lot (beta 1.2, 0.8).
## Funnels and heat maps
- A funnel counts players who reached each step in order. State the time window. Count each player once.
- Split by build. A new step or event name breaks old funnels.
- A heat-map cell with k independent events has about `1.96/sqrt(k)` relative error: ±62 % at 10, ±20 % at 100 (computed).
- Make cells larger until the hot ones hold 100. Divide deaths by visits, or busy paths look deadly.
- One stuck player can paint a cell. Cap events per player per cell.
- Sample by player, not by event, or funnels break. Store the sample rate in the event. Never sample crashes first.
## Not run by anyone here
No SDK was built or called. No minidump was symbolised. No Unity, Unreal or browser crash path. No power cut.
## Sources
Opened 2026-12-31.
- [stuhlmeier/gdpr](https://github.com/stuhlmeier/gdpr) (CC BY-SA 4.0; a summary, not the legal text), [MDN on GDPR](https://github.com/mdn/content/blob/main/files/en-us/web/privacy/regulations/gdpr/index.md) (CC BY-SA); [sentry-native](https://github.com/getsentry/sentry-native): README, `sentry.h`, `sentry_options.c` (MIT)
- Breakpad [overview](https://github.com/google/breakpad/blob/main/docs/getting_started_with_breakpad.md) and [symbol files](https://github.com/google/breakpad/blob/main/docs/symbol_files.md) (BSD-3); [Crashpad design](https://github.com/chromium/crashpad/blob/main/doc/overview_design.md) (Apache-2.0)
- [Godot logging](https://github.com/godotengine/godot-docs/blob/stable/tutorials/scripting/logging.rst) (CC BY 3.0); [CloudEvents spec](https://github.com/cloudevents/spec/blob/main/cloudevents/spec.md) (Apache-2.0)
- [MDN sendBeacon](https://github.com/mdn/content/blob/main/files/en-us/web/api/navigator/sendbeacon/index.md) (CC BY-SA); [PostHog persistence](https://github.com/PostHog/posthog.com/blob/master/contents/docs/libraries/js/persistence.mdx) (docs; read only); [GameAnalytics JS SDK](https://github.com/GameAnalytics/GA-SDK-JAVASCRIPT): its crash reporting is opt-in (read only)

Not read: EUR-Lex, ePrivacy rules for device storage, COPPA text, store policies.
