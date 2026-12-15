#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "DCCGameMode.generated.h"

UCLASS()
class ADCCGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	ADCCGameMode();

	virtual void InitGameState() override;
	virtual void PostLogin(APlayerController* NewPlayer) override;
	virtual void BeginPlay() override;
	virtual bool SetPause(APlayerController* PC, FCanUnpause CanUnpauseDelegate = FCanUnpause()) override;

private:
	// Headless self test, enabled with the command-line switch -DCCSelfTest. Exercises the slice's server logic.
	void SelfTestStep();
	void Check(bool bOk, const FString& What);
	void Next(float Delay);
	void Teleport(AActor* A, const FVector& Where) const;

	UPROPERTY() TObjectPtr<class ADCCEnemy> TestEnemy;
	float HealthBefore = 0.f;
	FTimerHandle StartTimer;
	FVector StartWhere = FVector::ZeroVector;
	float StartYaw = 0.f;
	int32 StartTries = 0;
	void ApplyDebugStart();
	FTimerHandle SelfTestTimer;
	bool bSelfTest = false;
	int32 Step = 0;
	int32 Passed = 0;
	int32 Failed = 0;
};
