#pragma once

#include "CoreMinimal.h"
#include "DCCEnemy.h"
#include "DCCBoss.generated.h"

/** Neighbourhood boss: tougher melee, a telegraphed ground slam you dodge by leaving the circle, and an enrage at half health. */
UCLASS()
class ADCCBoss : public ADCCEnemy
{
	GENERATED_BODY()
public:
	ADCCBoss();

	UPROPERTY(EditAnywhere, Category = "DCC|Boss") float SlamRadius = 450.f;
	UPROPERTY(EditAnywhere, Category = "DCC|Boss") float SlamDamage = 30.f;
	UPROPERTY(EditAnywhere, Category = "DCC|Boss") float SlamWindup = 1.6f;
	UPROPERTY(EditAnywhere, Category = "DCC|Boss") float SlamCooldown = 7.f;
	UPROPERTY(Replicated, BlueprintReadOnly) bool bEnraged = false;

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:
	virtual void ServerThink(float DeltaSeconds) override;
	UFUNCTION(NetMulticast, Unreliable) void MulticastTelegraph(FVector Center, float Radius, float Seconds);
	void DoSlam(FVector Center);
	float NextSlamTime = 0.f;
	bool bSlamPending = false;
	FTimerHandle SlamTimer;
};
