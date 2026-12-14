#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DCCBossRoom.generated.h"

class UBoxComponent;
class USceneComponent;
class ADCCBoss;
class ADCCLootBox;

UENUM(BlueprintType)
enum class EDCCBossRoomState : uint8 { Idle, Active, Cleared };

/**
 * Neighbourhood boss room. When a crawler stays inside, the doors (any actors tagged DoorTag) lock, the boss spawns,
 * and the room only reopens when the boss dies, or when every crawler inside is dead (the room then resets).
 */
UCLASS()
class ADCCBossRoom : public AActor
{
	GENERATED_BODY()
public:
	ADCCBossRoom();

	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Trigger;
	UPROPERTY(VisibleAnywhere) TObjectPtr<USceneComponent> BossSpawn;

	UPROPERTY(EditAnywhere, Category = "DCC") TSubclassOf<ADCCBoss> BossClass;
	UPROPERTY(EditAnywhere, Category = "DCC") TSubclassOf<ADCCLootBox> RewardBoxClass;
	UPROPERTY(EditAnywhere, Category = "DCC") FName DoorTag = FName("DCCBossDoor");
	UPROPERTY(EditAnywhere, Category = "DCC") FString NeighbourhoodName = TEXT("The Boss Chamber");
	UPROPERTY(EditAnywhere, Category = "DCC") float LockDelay = 2.5f;
	UPROPERTY(EditAnywhere, Category = "DCC") float ResetDelay = 3.f;

	UPROPERTY(ReplicatedUsing = OnRep_State, BlueprintReadOnly) EDCCBossRoomState State = EDCCBossRoomState::Idle;
	UPROPERTY(Replicated) TObjectPtr<ADCCBoss> Boss;

	UFUNCTION() void OnRep_State();
	bool DoorsLocked() const { return State == EDCCBossRoomState::Active; }

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:
	UFUNCTION() void OnTriggerBegin(UPrimitiveComponent* C, AActor* Other, UPrimitiveComponent* OC, int32 Idx, bool bSweep, const FHitResult& Hit);
	UFUNCTION() void HandleBossKilled(class ADCCEnemy* Dead);
	void Activate();
	void ResetRoom();
	void ApplyDoors();
	int32 CountLivingCrawlersInside() const;
	void Announce(const FString& Title, const FString& Body, FLinearColor Color);

	TArray<TWeakObjectPtr<AActor>> Doors;
	FTimerHandle LockTimer;
	float EmptySince = -1.f;
};
