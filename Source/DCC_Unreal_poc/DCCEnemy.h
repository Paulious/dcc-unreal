#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "DCCEnemy.generated.h"

class UDCCStatsComponent;
class UStaticMeshComponent;
class ADCCPlayerState;
class UAnimSequence;
class UStaticMesh;

DECLARE_MULTICAST_DELEGATE_OneParam(FDCCEnemyKilled, class ADCCEnemy*);

/** Simple melee monster. Server-side chase/attack AI that needs no navmesh; ignores players in safe rooms. */
UCLASS()
class ADCCEnemy : public ACharacter
{
	GENERATED_BODY()
public:
	ADCCEnemy();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UDCCStatsComponent> Stats;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY(EditAnywhere, Category = "DCC") FString DisplayName = TEXT("Goblin");
	UPROPERTY(EditAnywhere, Category = "DCC") float MaxHealth = 60.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float AggroRadius = 1400.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float MoveSpeed = 340.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float AttackRange = 150.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float AttackDamage = 10.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float AttackCooldown = 1.3f;
	UPROPERTY(EditAnywhere, Category = "DCC") int32 XPReward = 20;
	UPROPERTY(EditAnywhere, Category = "DCC") float TintStrength = 0.f;
	UPROPERTY(EditAnywhere, Category = "DCC") FLinearColor BodyColor = FLinearColor::White;

	/** Goblin model scale (the boss enlarges it). */
	UPROPERTY(EditAnywhere, Category = "DCC") float MeshScale = 1.15f;

	/** If true the capsule and mesh offset are rescaled from MeshScale at BeginPlay (the boss lays itself out manually). */
	UPROPERTY(EditAnywhere, Category = "DCC|Variant") bool bFitToScale = true;
	/** Weapon held in the right hand (swings with the attack animation). */
	UPROPERTY(EditAnywhere, Category = "DCC|Variant") TObjectPtr<UStaticMesh> WeaponMesh;
	UPROPERTY(EditAnywhere, Category = "DCC|Variant") float WeaponScale = 1.f;
	UPROPERTY(EditAnywhere, Category = "DCC|Variant") FVector WeaponOffset = FVector(0.f, 0.f, 0.f);
	UPROPERTY(EditAnywhere, Category = "DCC|Variant") FRotator WeaponRotation = FRotator(0.f, 0.f, 0.f);
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly) TObjectPtr<UStaticMeshComponent> Weapon;

	FDCCEnemyKilled OnKilled;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

	virtual void Tick(float DeltaSeconds) override;
	virtual void BeginPlay() override;

protected:
	UFUNCTION() virtual void HandleDeath(AActor* Victim, AActor* Killer);
	virtual void ServerThink(float DeltaSeconds);
	APawn* FindTarget() const;
	float LastAttackTime = -100.f;

	// --- animation (single-node playback; state is derived locally on every machine) ---
	UPROPERTY() TObjectPtr<UAnimSequence> AnimIdle;
	UPROPERTY() TObjectPtr<UAnimSequence> AnimJog;
	UPROPERTY() TObjectPtr<UAnimSequence> AnimAttack1;
	UPROPERTY() TObjectPtr<UAnimSequence> AnimAttack2;
	UPROPERTY() TObjectPtr<UAnimSequence> AnimDeath;
	UPROPERTY(ReplicatedUsing = OnRep_AttackSeq) int32 AttackSeq = 0;
	UFUNCTION() void OnRep_AttackSeq();
	void PlayAttackAnim();
	void UpdateAnimation();
	uint8 AnimState = 255;
	double AttackAnimEnd = 0.0;
};
