#pragma once
#include "CoreMinimal.h"
#define WITH_DEV_AUTOMATION_TESTS 1
enum class EAutomationTestFlags : uint32 { ProductFilter = 0x04000000 };
constexpr EAutomationTestFlags EAutomationTestFlags_ApplicationContextMask = static_cast<EAutomationTestFlags>(0x1F);
constexpr EAutomationTestFlags operator|(EAutomationTestFlags a, EAutomationTestFlags b) { return static_cast<EAutomationTestFlags>(uint32(a) | uint32(b)); }
struct FAutomationTestBase {
    int Failures = 0;
    virtual ~FAutomationTestBase() = default;
    virtual bool RunTest(const FString& Parameters) = 0;
    bool TestTrue(const char* What, bool Ok) { if (!Ok) { ++Failures; std::printf("FAIL [Automation] %s\n", What); } return Ok; }
    static std::vector<FAutomationTestBase*>& All() { static std::vector<FAutomationTestBase*> V; return V; }
};
#define IMPLEMENT_SIMPLE_AUTOMATION_TEST(Class, Path, Flags) \
    struct Class : FAutomationTestBase { static constexpr EAutomationTestFlags F = (Flags); Class() { All().push_back(this); } bool RunTest(const FString& Parameters) override; }; \
    static Class Class##Instance;
