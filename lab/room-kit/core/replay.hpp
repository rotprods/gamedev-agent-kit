// Reference game: the same input must give the same hash on every machine, compiler and engine.
#pragma once
#include "room.hpp"

namespace room::replay {

inline constexpr std::uint32_t kGoldenTicks = 7200;
inline constexpr std::uint64_t kGoldenHash = 0xf7d9a2d4dc2f796full; // if a rule changes, update it on purpose

struct Rng { // deterministic, no global state
    std::uint64_t s;
    std::uint32_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return std::uint32_t(s >> 32); }
};

// Input depends on the TICK, not on the frame, so a replay is exact.
inline Input scripted(std::uint32_t t) {
    Rng r{0x9E3779B97F4A7C15ull ^ (std::uint64_t(t / 20) * 0xD1342543DE82EF95ull + 1)};
    r.next();
    const std::uint32_t v = r.next();
    return {std::int8_t(int(v % 3) - 1), std::int8_t(int(v / 3 % 3) - 1), t % 20 == 0};
}

inline std::uint64_t playAt(double fps, bool jitter, std::uint32_t untilTick) {
    State s; Clock c; Rng r{42};
    const int maxFrames = int(untilTick / 60.0 * fps * 4) + 1000; // every wait has a limit
    for (int frame = 0; s.tick < untilTick && frame < maxFrames; ++frame) {
        double f = 1e9 / fps;
        if (jitter) f *= 0.3 + (r.next() % 1400) / 1000.0;
        for (int n = c.ticks(std::int64_t(f)); n-- > 0 && s.tick < untilTick;) s = step(s, scripted(s.tick));
    }
    return s.tick == untilTick ? hash(s) : 0; // 0 = did not get there
}

} // namespace room::replay
