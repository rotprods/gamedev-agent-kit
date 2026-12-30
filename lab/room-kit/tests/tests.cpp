// Tests of the core. No dependencies. Exit 0 = all correct.
#include "../core/layout.hpp"
#include "../core/replay.hpp"
#include <chrono>
#include <cstdio>
#include <limits>
#include <vector>

static int failures = 0;
static const char* current = "";
#define CHECK(c) do { if (!(c)) { ++failures; std::printf("FAIL [%s] %s:%d %s\n", current, __FILE__, __LINE__, #c); return; } } while (0)

using namespace room;
using namespace room::replay;

static State walk(State s, float tx, float ty, int maxTicks = 600) {
    for (int i = 0; i < maxTicks; ++i) {
        const float dx = tx - s.x, dy = ty - s.y;
        const std::int8_t mx = dx > .03f ? 1 : dx < -.03f ? -1 : 0, my = dy > .03f ? 1 : dy < -.03f ? -1 : 0;
        if (!mx && !my) break;
        s = step(s, {mx, my, false});
    }
    return s;
}

static State solvedUntilDoor() { // takes the key and opens
    State s = walk({}, kKeyX, kKeyY);
    s = step(s, {0, 0, true});
    s = walk(s, 2.6f, 2.f);
    s = step(s, {0, 0, true});
    for (int i = 0; i < 60; ++i) s = step(s, {});
    return s;
}

static void playthrough() {
    State s = solvedUntilDoor();
    CHECK(s.hasKey && s.door == 1.f);
    s = walk(s, 5.5f, 2.f);
    CHECK(s.won && valid(s));
}

static void lockedDoor() {
    State s = walk({}, 2.6f, 2.f);
    Event e;
    s = step(s, {0, 0, true}, &e);
    CHECK(e == Event::DoorLocked && !s.doorOpening);
    s = walk(s, 5.5f, 2.f);
    CHECK(s.x < kWallX && !s.won);
}

static void wallIsSolidBesideOpenDoor() {
    State s = walk(solvedUntilDoor(), 2.6f, 3.4f);
    s = walk(s, 5.5f, 3.4f);
    CHECK(s.x < kWallX);
}

static void doorNeverCrushes() {
    State s = walk(solvedUntilDoor(), 3.f, 2.f);
    CHECK(nearWall(s.x));
    s = step(s, {0, 0, true}); // orders it to close while standing under it
    for (int i = 0; i < 120; ++i) s = step(s, {});
    CHECK(s.door > kDoorPassable && valid(s));
}

static void diagonalIsNotFaster() {
    State a{}, b{};
    for (int i = 0; i < 20; ++i) { a = step(a, {1, 0, false}); b = step(b, {1, 1, false}); }
    const float da = a.x - 1.f, db = std::sqrt((b.x - 1.f) * (b.x - 1.f) + (b.y - 1.f) * (b.y - 1.f));
    CHECK(std::fabs(da - db) < 1e-3f);
}

static void sameResultAtAnyFrameRate() {
    const auto ref = playAt(60, false, 7200);
    CHECK(ref == kGoldenHash);
    CHECK(playAt(30, false, 7200) == ref);
    CHECK(playAt(144, false, 7200) == ref);
    CHECK(playAt(240, true, 7200) == ref);
    CHECK(playAt(45, true, 7200) == ref);
}

static void clockKeepsRealTime() { // 10 s of screen time must be 600 ticks at any rate
    for (int fps : {30, 60, 72, 90, 120, 144, 240}) {
        Clock c; int ticks = 0;
        for (int i = 0; i < fps * 10; ++i) ticks += c.ticks(Clock::kSecond / fps);
        CHECK(ticks >= 599 && ticks <= 600);
    }
}

static void clockSurvivesBadFrames() {
    Clock c;
    CHECK(c.ticks(-5'000'000'000) == 0 && c.acc >= 0);
    CHECK(c.ticks(std::numeric_limits<std::int64_t>::max()) == Clock::kMaxTicksPerFrame && c.acc >= 0 && c.acc < Clock::kSecond);
    c = {}; CHECK(c.ticks(Clock::kSecond / 30 + 1) == 2);
}

static void saveLoadContinuesIdentically() {
    State s = solvedUntilDoor(); // the lamp is still swinging
    CHECK(s.lampVel != 0.f);
    auto l = load(save(s));
    CHECK(l.has_value());
    State a = s, b = *l;
    for (std::uint32_t t = 0; t < 300; ++t) { a = step(a, scripted(t)); b = step(b, scripted(t)); }
    CHECK(hash(a) == hash(b) && a.lamp == b.lamp && a.lampVel == b.lampVel);
}

static void corruptSavesAreRejected() {
    const Save good = save(solvedUntilDoor());
    CHECK(!load(std::span(good).first(5)));
    Save bad = good; bad[1] = 99; CHECK(!load(bad));
    bad = good; bad[3] = std::bit_cast<std::uint32_t>(std::numeric_limits<float>::quiet_NaN()); CHECK(!load(bad));
    bad = good; bad[3] = std::bit_cast<std::uint32_t>(1e9f); CHECK(!load(bad));
    Rng r{7}; // random garbage: rejected, or it gives a valid state
    for (int i = 0; i < 200000; ++i) {
        bad = good; bad[2 + r.next() % 7] ^= 1u << (r.next() % 32);
        if (auto l = load(bad)) CHECK(valid(*l) && valid(step(*l, {1, 1, true})));
    }
}

static void abortLeavesNoTrace() { // undo = keep the previous copy
    const State before = solvedUntilDoor();
    const auto h = hash(before);
    State trial = before;
    for (std::uint32_t t = 0; t < 500; ++t) trial = step(trial, scripted(t));
    CHECK(hash(trial) != h && hash(before) == h);
}

static void invariantsHoldUnderRandomPlay() {
    int won = 0, keys = 0;
    for (std::uint64_t seed = 1; seed <= 400; ++seed) {
        Rng r{seed * 0x9E3779B97F4A7C15ull};
        State s = seed % 2 ? State{} : solvedUntilDoor(); // half of them start with the door open
        Input in;
        for (int t = 0; t < 3000; ++t) {
            if (t % 15 == 0) in = {std::int8_t(int(r.next() % 3) - 1), std::int8_t(int(r.next() % 3) - 1), false};
            in.interact = r.next() % 20 == 0;
            s = step(s, in);
            CHECK(valid(s));
        }
        won += s.won; keys += s.hasKey;
    }
    CHECK(won > 50 && keys > 250); // if random play never reaches the end, the test proves nothing
}

using layout::Box;
using layout::Issue;
static std::vector<Box> chest() {
    return {{"chest", {600, 400, 300}, {0, 0, 200}, {}, 1, false},
            {"foot_l", {60, 60, 50}, {-220, 0, 25}, {"chest"}, 1, false},
            {"foot_r", {60, 60, 50}, {220, 0, 25}, {"chest"}, 1, false},
            {"post_l", {30, 30, 100}, {-250, 0, 400}, {"chest"}, 1, false},
            {"post_r", {30, 30, 100}, {250, 0, 400}, {"chest"}, 1, false},
            {"bar", {530, 30, 30}, {0, 0, 465}, {"post_l", "post_r"}, 1, true}};
}
static bool has(const std::vector<Issue>& v, Issue::Kind k, const char* p) {
    for (auto& i : v) if (i.kind == k && i.part == p) return true;
    return false;
}

static void layoutChecker() {
    CHECK(layout::findIssues(chest()).empty());
    auto b = chest(); b[5].at[2] += 20;
    auto r = layout::findIssues(b);
    CHECK(has(r, Issue::Gap, "bar") && r[0].mm == 20 && has(r, Issue::Floating, "bar"));
    b = chest(); b[5].at[2] -= 5; CHECK(has(layout::findIssues(b), Issue::Overlap, "bar"));
    b = chest(); b[5].scale = 1.2f; CHECK(has(layout::findIssues(b), Issue::ScaledKit, "bar"));
    b = chest(); b[3].on = {"nothing"}; CHECK(has(layout::findIssues(b), Issue::BadSupport, "post_l"));
    b = chest(); b[1].at[2] -= 3; CHECK(has(layout::findIssues(b), Issue::BelowGround, "foot_l"));
    // Two parts that hold each other up in the air: no gaps, but they float.
    b = chest();
    b.push_back({"a", {100, 100, 100}, {1000, 0, 1000}, {"b"}, 1, false});
    b.push_back({"b", {100, 100, 100}, {1000, 0, 1100}, {"a"}, 1, false});
    r = layout::findIssues(b);
    CHECK(!has(r, Issue::Gap, "a") && has(r, Issue::Floating, "a") && has(r, Issue::Floating, "b"));
}

static void bench() {
    using clk = std::chrono::steady_clock;
    std::vector<State> w(10000);
    auto t0 = clk::now();
    for (std::uint32_t t = 0; t < 600; ++t) { const Input in = scripted(t); for (auto& s : w) s = step(s, in); }
    const double ns = std::chrono::duration<double, std::nano>(clk::now() - t0).count() / (600.0 * w.size());
    std::uint64_t h = 0; for (auto& s : w) h ^= hash(s) + s.tick;
    std::printf("BENCH %.1f ns per step (%llu)\n", ns, (unsigned long long)(h & 0xF));
}

int main(int argc, char** argv) {
    if (argc > 1 && argv[1][0] == 'h') { std::printf("%016llx\n", (unsigned long long)playAt(60, false, kGoldenTicks)); return 0; }
    if (argc > 1 && argv[1][0] == 'b') { bench(); return 0; }
    int total = 0;
#define RUN(f) do { current = #f; ++total; f(); } while (0)
    RUN(playthrough); RUN(lockedDoor); RUN(wallIsSolidBesideOpenDoor); RUN(doorNeverCrushes); RUN(diagonalIsNotFaster);
    RUN(sameResultAtAnyFrameRate); RUN(clockKeepsRealTime); RUN(clockSurvivesBadFrames); RUN(saveLoadContinuesIdentically); RUN(corruptSavesAreRejected);
    RUN(abortLeavesNoTrace); RUN(invariantsHoldUnderRandomPlay); RUN(layoutChecker);
    std::printf("TESTS %d FAILURES %d\n", total, failures);
    return failures ? 1 : 0;
}
