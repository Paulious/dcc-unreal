#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "DCCStatsComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FDCCDeathSignature, AActor*, Victim, AActor*, Killer);

/** Health + death for players and monsters. Server-authoritative. */
UCLASS(ClassGroup = (DCC), meta = (BlueprintSpawnableComponent))
class UDCCStatsComponent : public UActorComponent
{
	GENERATED_BODY()
public:
	UDCCStatsComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Replicated, Category = "DCC") float MaxHealth = 150.f;
	UPROPERTY(BlueprintReadOnly, Replicated, Category = "DCC") float Health = 150.f;
	UPROPERTY(BlueprintReadOnly, Replicated, Category = "DCC") bool bDead = false;

	UPROPERTY(BlueprintAssignable) FDCCDeathSignature OnDeath;

	/** Controllers that damaged this actor (server only), used to share XP and credit. */
	TArray<TWeakObjectPtr<AController>> Attackers;

	float GetHealthFraction() const { return MaxHealth > 0.f ? FMath::Clamp(Health / MaxHealth, 0.f, 1.f) : 0.f; }
	void Heal(float Amount);
	void SetMaxHealth(float NewMax, bool bFill);

	virtual void BeginPlay() override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

private:
	UFUNCTION() void HandleAnyDamage(AActor* DamagedActor, float Damage, const UDamageType* DamageType, AController* InstigatedBy, AActor* DamageCauser);
};
