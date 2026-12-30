#include "RoomSubsystem.h"

#include "Engine/World.h"
#include "Stats/Stats.h"

void URoomSubsystem::SetMove(int32 X, int32 Y)
{
	PendingInput.mx = static_cast<int8>(FMath::Clamp(X, -1, 1));
	PendingInput.my = static_cast<int8>(FMath::Clamp(Y, -1, 1));
}

void URoomSubsystem::PressInteract()
{
	PendingInput.interact = true;
}

void URoomSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);

	const int64 FrameNs = FMath::RoundToInt64(static_cast<double>(DeltaTime) * 1e9);
	for (int32 Remaining = FixedClock.ticks(FrameNs); Remaining > 0; --Remaining)
	{
		PreviousState = CurrentState;
		room::Event StepEvent = room::Event::None;
		CurrentState = room::step(CurrentState, PendingInput, &StepEvent);
		PendingInput.interact = false; // one press counts once
		if (StepEvent != room::Event::None)
		{
			OnRoomEvent.Broadcast(static_cast<uint8>(StepEvent));
		}
	}
}

float URoomSubsystem::GetFrameAlpha() const
{
	return static_cast<float>(static_cast<double>(FixedClock.acc) / static_cast<double>(room::Clock::kSecond));
}

FVector URoomSubsystem::GetPlayerLocation() const
{
	// Metres to centimetres. Unreal is left-handed: Y is inverted so that the room is not mirrored.
	const float Alpha = GetFrameAlpha();
	const float X = FMath::Lerp(PreviousState.x, CurrentState.x, Alpha);
	const float Y = FMath::Lerp(PreviousState.y, CurrentState.y, Alpha);
	return FVector(X * 100.f, -Y * 100.f, 0.f);
}

float URoomSubsystem::GetDoorAlpha() const
{
	return FMath::Lerp(PreviousState.door, CurrentState.door, GetFrameAlpha());
}

TStatId URoomSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(URoomSubsystem, STATGROUP_Tickables);
}

bool URoomSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE; // does not run in the editor
}
