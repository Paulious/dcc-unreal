#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameStateBase.h"
#include "DCCGameState.generated.h"

/** Holds the Floor 1 "play clock": it only counts down while at least one crawler is connected. */
UCLASS()
class ADCCGameState : public AGameStateBase
{
	GENERATED_BODY()
public:
	ADCCGameState();

	UPROPERTY(Replicated, BlueprintReadOnly) float PlayClockRemaining = 35.f * 3600.f;
	UPROPERTY(Replicated, BlueprintReadOnly) float PlayClockTotal = 35.f * 3600.f;
	UPROPERTY(Replicated, BlueprintReadOnly) bool bFloorCollapsed = false;
	/** The book's timer is 5 in-fiction days; the play clock is scaled onto this. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly) float DisplayDays = 5.f;

	int32 NextCrawlerNumber = 4119;

	FString GetCollapseText() const;

	virtual void Tick(float DeltaSeconds) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
