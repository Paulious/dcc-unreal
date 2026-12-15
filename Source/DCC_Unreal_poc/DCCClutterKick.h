#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "DCCClutterKick.generated.h"

class UPrimitiveComponent;
class UStaticMeshComponent;

/** Floor clutter blocks the walk. On contact, shove that prop aside so the player keeps moving. */
UCLASS(ClassGroup = (DCC))
class UDCCClutterKick : public UActorComponent
{
	GENERATED_BODY()
public:
	UDCCClutterKick();

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	void HoldFacing(class ACharacter* OwnerChar);
	void ApplyWishFacing(class ACharacter* OwnerChar);
	void ReleaseFacing(class ACharacter* OwnerChar);
	UFUNCTION()
	void OnCapsuleHit(UPrimitiveComponent* HitComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, FVector NormalImpulse, const FHitResult& Hit);

	bool ShouldKick(AActor* OtherActor, UStaticMeshComponent* Mesh) const;
	void Kick(AActor* OtherActor, UStaticMeshComponent* Mesh, const FHitResult& Hit);

	TSet<TWeakObjectPtr<AActor>> Kicked;
	float FaceLockUntil = -1.f;
	bool bHoldingFacing = false;
	FRotator SavedRotationRate = FRotator::ZeroRotator;
};
