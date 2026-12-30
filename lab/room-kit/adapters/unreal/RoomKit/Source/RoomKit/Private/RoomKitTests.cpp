#include "Misc/AutomationTest.h"
#include "core/replay.hpp"

#if WITH_DEV_AUTOMATION_TESTS

// The reference game inside Unreal must give the same hash as outside. Needs 5.5 or later.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRoomKitGoldenReplayTest, "RoomKit.GoldenReplay",
	EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

bool FRoomKitGoldenReplayTest::RunTest(const FString& Parameters)
{
	const uint64 Hash = room::replay::playAt(60.0, false, room::replay::kGoldenTicks);
	TestTrue(TEXT("Same hash as the core outside the engine"), Hash == room::replay::kGoldenHash);
	return true;
}

#endif
