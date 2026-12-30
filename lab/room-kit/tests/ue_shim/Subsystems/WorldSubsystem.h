#pragma once
#include "CoreMinimal.h"
namespace EWorldType { enum Type { None, Game, Editor, PIE, EditorPreview, GamePreview, GameRPC, Inactive }; }
class UObject { public: virtual ~UObject() = default; };
class UWorldSubsystem : public UObject { protected: virtual bool DoesSupportWorldType(const EWorldType::Type) const { return true; } };
class FTickableGameObject { public: virtual ~FTickableGameObject() = default; virtual void Tick(float) = 0; virtual TStatId GetStatId() const = 0; };
class UTickableWorldSubsystem : public UWorldSubsystem, public FTickableGameObject {
public:
    int SuperTicks = 0;
    void Tick(float) override { ++SuperTicks; }
    TStatId GetStatId() const override = 0;
};
