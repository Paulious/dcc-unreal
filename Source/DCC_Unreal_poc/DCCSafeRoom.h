#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DCCSafeRoom.generated.h"

class UBoxComponent;

/** Players inside are safe from monsters (they ignore you), heal quickly, and can open loot boxes. */
UCLASS()
class ADCCSafeRoom : public AActor
{
	GENERATED_BODY()
public:
	ADCCSafeRoom();

	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Zone;
	UPROPERTY(EditAnywhere, Category = "DCC") float HealPerSecond = 20.f;

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

protected:
	UFUNCTION() void OnBegin(UPrimitiveComponent* C, AActor* Other, UPrimitiveComponent* OC, int32 Idx, bool bSweep, const FHitResult& Hit);
	UFUNCTION() void OnEnd(UPrimitiveComponent* C, AActor* Other, UPrimitiveComponent* OC, int32 Idx);
};
