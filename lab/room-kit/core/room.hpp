// Core of "one playable room". No engine, clock, I/O, dynamic memory or global state.
// The whole game is step(state, input) -> state. Units: metres, seconds. Floor at Z = 0.
#pragma once
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <optional>
#include <span>

// Same game on every compiler: fusing a multiply and an add (FMA) is forbidden. GCC also needs -ffp-contract=off.
#if defined(__clang__)
#pragma clang fp contract(off)
#elif defined(_MSC_VER)
#pragma fp_contract(off)
#endif

#ifndef MUTANT
#define MUTANT 0 // 0 = correct code. 1..9 = a bug added on purpose (see tools/gate.sh)
#endif

namespace room {

inline constexpr int kTicksPerSecond = 60;
inline constexpr float kDt = 1.f / kTicksPerSecond;
inline constexpr float kWidth = 6.f, kDepth = 4.f;             // outer room
inline constexpr float kWallX = 3.f, kGapMin = 1.5f, kGapMax = 2.5f; // partition with a door
inline constexpr float kRadius = 0.3f, kSpeed = 3.f, kReach = 0.8f;
inline constexpr float kDoorRate = 1.5f, kDoorPassable = 0.9f;
inline constexpr float kKeyX = 1.f, kKeyY = 3.f;
inline constexpr float kLampStiffness = 40.f, kLampDamping = 0.8f, kLampKick = 1.5f;

static_assert(kGapMax - kGapMin > 2 * kRadius, "the character must fit through the door");
static_assert(kSpeed * kDt < kRadius, "one step must not cross the partition");

struct Input {
    std::int8_t mx = 0, my = 0; // -1, 0, 1
    bool interact = false;      // a press, not a hold
};

enum class Event : std::uint8_t { None, KeyTaken, DoorLocked, DoorToggled, Won };

struct State {
    std::uint32_t tick = 0;
    float x = 1.f, y = 1.f;
    float door = 0.f; // 0 closed, 1 open
    float lamp = 0.f, lampVel = 0.f;
    bool hasKey = false, doorOpening = false, won = false;
};

constexpr bool nearWall(float x) { return x > kWallX - kRadius && x < kWallX + kRadius; }
constexpr bool inGap(float y) { return y >= kGapMin + kRadius && y <= kGapMax - kRadius; }

// NaN and infinity by bits: "x == x" is not reliable with fast math (/fp:fast, the normal mode of Unreal).
constexpr bool finite(float f) { return (std::bit_cast<std::uint32_t>(f) & 0x7F800000u) != 0x7F800000u; }

// Invariants: must ALWAYS hold, with any input.
constexpr bool valid(const State& s) {
    const bool numbers = finite(s.x) && finite(s.y) && finite(s.door) && finite(s.lamp) && finite(s.lampVel);
    return numbers && s.x >= kRadius && s.x <= kWidth - kRadius && s.y >= kRadius && s.y <= kDepth - kRadius &&
           s.door >= 0.f && s.door <= 1.f && s.lamp > -2.f && s.lamp < 2.f && s.lampVel > -50.f && s.lampVel < 50.f &&
           (!nearWall(s.x) || (inGap(s.y) && s.door > kDoorPassable)) && // never inside the partition
           (s.hasKey || (s.door == 0.f && !s.doorOpening && s.x < kWallX)) && // no key, no door
           (!s.won || s.hasKey);
}

inline State step(State s, Input in, Event* ev = nullptr, float dt = kDt) {
    if (ev) *ev = Event::None;
    auto emit = [&](Event e) { if (ev) *ev = e; };

    if (in.interact) {
        const float kx = s.x - kKeyX, ky = s.y - kKeyY;
        const float dx = s.x - kWallX, dy = s.y - (kGapMin + kGapMax) / 2;
        if (!s.hasKey && kx * kx + ky * ky < kReach * kReach) {
            s.hasKey = true;
            emit(Event::KeyTaken);
        } else if (dx * dx + dy * dy < kReach * kReach) {
#if MUTANT == 2
            const bool allowed = true; // bug: the door ignores the key
#else
            const bool allowed = s.hasKey;
#endif
            if (allowed) { s.doorOpening = !s.doorOpening; emit(Event::DoorToggled); }
            else emit(Event::DoorLocked);
        }
    }

    float vx = in.mx, vy = in.my;
#if MUTANT != 8 // bug 8: 41 % faster on the diagonal
    if (in.mx != 0 && in.my != 0) { const float k = 1.f / std::sqrt(2.f); vx *= k; vy *= k; }
#endif
    auto clampf = [](float v, float lo, float hi) { return v < lo ? lo : (v > hi ? hi : v); };
    const bool open = s.door > kDoorPassable;
    const float nx = clampf(s.x + vx * kSpeed * dt, kRadius, kWidth - kRadius);
#if MUTANT == 3
    if (!nearWall(nx) || open) s.x = nx; // bug: with the door open you walk through the partition
#else
    if (!nearWall(nx) || (open && inGap(s.y))) s.x = nx;
#endif
    const float ny = clampf(s.y + vy * kSpeed * dt, kRadius, kDepth - kRadius);
    if (!nearWall(s.x) || (open && inGap(ny))) s.y = ny;

    const float before = s.door;
    if (s.doorOpening) s.door = clampf(s.door + kDoorRate * dt, 0.f, 1.f);
#if MUTANT == 5
    else s.door = clampf(s.door - kDoorRate * dt, 0.f, 1.f); // bug: the door crushes the player
#else
    else if (!nearWall(s.x)) s.door = clampf(s.door - kDoorRate * dt, 0.f, 1.f);
#endif
    if (before < 1.f && s.door == 1.f) s.lampVel = kLampKick; // the slam of the door moves the lamp

    // Damped spring, semi-implicit Euler. Only + and *: no trigonometry that depends on libm.
    s.lampVel += (-kLampStiffness * s.lamp - kLampDamping * s.lampVel) * dt;
    s.lamp += s.lampVel * dt;

    if (!s.won && s.x > kWidth - 1.f) { s.won = true; emit(Event::Won); }
    ++s.tick;
    return s;
}

// Fixed step with an INTEGER accumulator: screen time in nanoseconds, no floating point drift.
struct Clock {
    std::int64_t acc = 0;
    static constexpr std::int64_t kSecond = 1'000'000'000;
    static constexpr int kMaxTicksPerFrame = 8; // avoids the spiral when the machine cannot keep up
    int ticks(std::int64_t frameNs) {
#if MUTANT != 9 // bug 9: a negative frame leaves the clock in debt
        if (frameNs < 0) frameNs = 0;
#endif
        if (frameNs > kSecond) frameNs = kSecond; // after a long pause: no overflow, no fast forward
        acc += frameNs * kTicksPerSecond;
        int n = static_cast<int>(acc / kSecond);
#if MUTANT == 6
        acc = 0; // bug: the remainder is lost and the game runs slow at 144 Hz
#else
        acc %= kSecond;
#endif
#if MUTANT == 1
        return n > 1 ? 1 : n; // bug: at 30 fps the game runs at half speed
#else
        return n > kMaxTicksPerFrame ? kMaxTicksPerFrame : n;
#endif
    }
};

// Save: explicit format with a version. Loading validates everything; a corrupt file never enters the game.
inline constexpr std::uint32_t kSaveMagic = 0x4D4F4F52, kSaveVersion = 1;
using Save = std::array<std::uint32_t, 9>;

inline Save save(const State& s) {
    auto b = [](float f) { return std::bit_cast<std::uint32_t>(f); };
    float lampVel = s.lampVel;
#if MUTANT == 4
    lampVel = 0.f; // bug: one field is forgotten
#endif
    return {kSaveMagic, kSaveVersion, s.tick, b(s.x), b(s.y), b(s.door), b(s.lamp), b(lampVel),
            std::uint32_t(s.hasKey) | std::uint32_t(s.doorOpening) << 1 | std::uint32_t(s.won) << 2};
}

inline std::optional<State> load(std::span<const std::uint32_t> d) {
    if (d.size() != std::tuple_size_v<Save> || d[0] != kSaveMagic || d[1] != kSaveVersion || d[8] > 7) return {};
    auto f = [](std::uint32_t u) { return std::bit_cast<float>(u); };
    State s{d[2], f(d[3]), f(d[4]), f(d[5]), f(d[6]), f(d[7]), (d[8] & 1) != 0, (d[8] & 2) != 0, (d[8] & 4) != 0};
#if MUTANT != 7 // bug 7: any content is accepted
    if (!valid(s)) return {};
#endif
    return s;
}

// Bitwise hash of the state: two equal games give the same one.
inline std::uint64_t hash(const State& s) {
    std::uint64_t h = 1469598103934665603ull;
    for (std::uint32_t w : save(s)) h = (h ^ w) * 1099511628211ull;
    return h;
}

} // namespace room
