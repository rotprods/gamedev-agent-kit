// THIS IS NOT UNREAL. Minimal imitation of its API, to compile and test the adapter without the engine.
// Signatures compared with the public 5.9 documentation. Does not run UnrealHeaderTool or UnrealBuildTool.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <string>
#include <vector>
using int8 = std::int8_t; using uint8 = std::uint8_t; using int32 = std::int32_t; using uint32 = std::uint32_t;
using int64 = long long; using uint64 = unsigned long long; // as in Unreal: not always std::int64_t
#define TEXT(s) s
#define PI (3.1415926535897932f)
// Engine macros that clash with ordinary names.
#define check(expr) do { if (!(expr)) std::abort(); } while (0)
#define verify(expr) check(expr)
#define ensure(expr) (!!(expr))
#define UCLASS(...)
#define UFUNCTION(...)
#define UPROPERTY(...)
#define ROOMKIT_API
using FString = std::string;
struct FVector { double X, Y, Z; FVector(double x, double y, double z) : X(x), Y(y), Z(z) {} };
struct FMath {
    template <class T> static T Clamp(T v, T lo, T hi) { return v < lo ? lo : v > hi ? hi : v; }
    static float Lerp(float a, float b, float t) { return a + t * (b - a); }
    static int64 RoundToInt64(double v) { return static_cast<int64>(std::floor(v + 0.5)); }
};
struct TStatId {};
#define DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(Name, Type, Param) \
    struct Name { std::vector<std::function<void(Type)>> Fns; void Broadcast(Type Param) const { for (auto& Fn : Fns) Fn(Param); } }
