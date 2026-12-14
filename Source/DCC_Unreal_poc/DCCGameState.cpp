#include "DCCGameState.h"
#include "DCCPlayerState.h"
#include "Net/UnrealNetwork.h"

ADCCGameState::ADCCGameState()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = true;
}

void ADCCGameState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCGameState, PlayClockRemaining);
	DOREPLIFETIME(ADCCGameState, PlayClockTotal);
	DOREPLIFETIME(ADCCGameState, bFloorCollapsed);
}

void ADCCGameState::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!HasAuthority() || bFloorCollapsed || PlayerArray.Num() == 0) { return; }
	PlayClockRemaining = FMath::Max(0.f, PlayClockRemaining - DeltaSeconds);
	if (PlayClockRemaining <= 0.f)
	{
		bFloorCollapsed = true;
		for (APlayerState* PS : PlayerArray)
		{
			if (ADCCPlayerState* D = Cast<ADCCPlayerState>(PS))
			{
				D->Toast(TEXT("The level has collapsed."), TEXT("Everything that was not claimed is forfeit."), FLinearColor::Red, 10.f);
			}
		}
	}
}

FString ADCCGameState::GetCollapseText() const
{
	const float Scale = PlayClockTotal > 0.f ? (DisplayDays * 86400.f) / PlayClockTotal : 1.f;
	const int32 Total = FMath::FloorToInt(PlayClockRemaining * Scale);
	const int32 D = Total / 86400, H = (Total % 86400) / 3600, M = (Total % 3600) / 60;
	return FString::Printf(TEXT("Time to Level Collapse: %dd %02dh %02dm"), D, H, M);
}
