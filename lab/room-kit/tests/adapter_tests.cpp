// Tests the REAL Unreal adapter against the simulated API in tests/ue_shim. Exit 0 = correct.
#include "RoomSubsystem.h"
#include "Misc/AutomationTest.h"
#include "core/layout.hpp" // must live with the macros of the engine
#include "core/replay.hpp"

static int failures = 0;
static const char* current = "";
#define CHECK(c) do { if (!(c)) { ++failures; std::printf("FAIL [%s] line %d: %s\n", current, __LINE__, #c); return; } } while (0)
struct Probe : URoomSubsystem { using URoomSubsystem::DoesSupportWorldType; };
static constexpr float kFrame = 1.f / 60.f;
static bool near(double a, double b, double tol = 0.02) { return std::fabs(a - b) < tol; }

static void startsInCentimetresAndLeftHanded() { Probe s; const FVector p = s.GetPlayerLocation(); CHECK(near(p.X, 100) && near(p.Y, -100) && near(p.Z, 0)); }
static void callsSuperTick() { Probe s; s.Tick(kFrame); CHECK(s.SuperTicks == 1); }
static void onlyRunsInGameWorlds() {
    Probe s;
    CHECK(s.DoesSupportWorldType(EWorldType::Game) && s.DoesSupportWorldType(EWorldType::PIE));
    CHECK(!s.DoesSupportWorldType(EWorldType::Editor) && !s.DoesSupportWorldType(EWorldType::EditorPreview));
}
static void interpolatesBetweenSteps() { // at 240 fps every frame must move, not one jump every four
    Probe s; s.SetMove(9, 0); // clamped to 1
    for (int i = 0; i < 40; ++i) s.Tick(1.f / 240.f);
    double last = s.GetPlayerLocation().X;
    for (int i = 0; i < 24; ++i) { s.Tick(1.f / 240.f); const double x = s.GetPlayerLocation().X; CHECK(near(x - last, 1.25)); last = x; }
}
static void onePressIsOneInteraction() { // a slow frame gives several steps: the door must not open and close
    Probe s; std::vector<uint8> events;
    s.OnRoomEvent.Fns.push_back([&](uint8 e) { events.push_back(e); });
    auto go = [&](int x, int y, int frames) { s.SetMove(x, y); for (int i = 0; i < frames; ++i) s.Tick(kFrame); s.SetMove(0, 0); };
    go(0, 1, 36); s.PressInteract(); s.Tick(kFrame);      // key
    CHECK(events == std::vector<uint8>{1});
    go(1, 0, 32); go(0, -1, 18); s.PressInteract(); s.Tick(0.1f); // door, six steps in one frame
    CHECK((events == std::vector<uint8>{1, 3}));
    for (int i = 0; i < 60; ++i) s.Tick(kFrame);
    CHECK(near(s.GetDoorAlpha(), 1));
    go(1, 0, 70);
    CHECK((events == std::vector<uint8>{1, 3, 4}));
}
static void pressWaitsForTheNextStep() { // at 240 fps, three of every four frames give no step
    Probe s; int locked = 0; s.OnRoomEvent.Fns.push_back([&](uint8 e) { locked += e == 1; });
    s.SetMove(0, 1); for (int i = 0; i < 36; ++i) s.Tick(kFrame);
    s.PressInteract(); for (int i = 0; i < 8; ++i) s.Tick(1.f / 240.f);
    CHECK(locked == 1);
}
static void survivesNegativeFrame() { Probe s; s.Tick(-1.f); CHECK(near(s.GetPlayerLocation().X, 100)); }
static void layoutLivesWithEngineMacros() { CHECK(layout::findIssues({{"a", {10, 10, 10}, {0, 0, 5}, {}, 1.f, false}}).empty()); }
static void automationTestsPass() {
    CHECK(!FAutomationTestBase::All().empty());
    for (auto* t : FAutomationTestBase::All()) CHECK(t->RunTest("") && t->Failures == 0);
}

int main() {
    int total = 0;
#define RUN(f) do { current = #f; ++total; f(); } while (0)
    RUN(startsInCentimetresAndLeftHanded); RUN(callsSuperTick); RUN(onlyRunsInGameWorlds); RUN(interpolatesBetweenSteps);
    RUN(onePressIsOneInteraction); RUN(pressWaitsForTheNextStep); RUN(survivesNegativeFrame); RUN(layoutLivesWithEngineMacros); RUN(automationTestsPass);
    std::printf("ADAPTER %d FAILURES %d\n", total, failures);
    return failures ? 1 : 0;
}
