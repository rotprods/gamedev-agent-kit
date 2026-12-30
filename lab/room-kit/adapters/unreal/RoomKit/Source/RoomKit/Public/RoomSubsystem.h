// Translates between Unreal and the core. NO game rules here: if one appears, it goes to core/room.hpp.
// Other modules use this class and never call room::step: they would compile the core with other maths.
#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "core/room.hpp"
#include "RoomSubsystem.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FRoomEvent, uint8, RoomEvent);

UCLASS()
class ROOMKIT_API URoomSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	// Input is stored and used in the next fixed step.
	UFUNCTION(BlueprintCallable, Category = "Room")
	void SetMove(int32 X, int32 Y);

	UFUNCTION(BlueprintCallable, Category = "Room")
	void PressInteract();

	// Interpolated position for drawing, in Unreal centimetres.
	UFUNCTION(BlueprintPure, Category = "Room")
	FVector GetPlayerLocation() const;

	UFUNCTION(BlueprintPure, Category = "Room")
	float GetDoorAlpha() const;

	// Value of room::Event: 1 key taken, 2 door locked, 3 door toggled, 4 won.
	UPROPERTY(BlueprintAssignable, Category = "Room")
	FRoomEvent OnRoomEvent;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	float GetFrameAlpha() const;

	// Plain values: the garbage collector is not involved.
	room::State PreviousState;
	room::State CurrentState;
	room::Clock FixedClock;
	room::Input PendingInput;
};
