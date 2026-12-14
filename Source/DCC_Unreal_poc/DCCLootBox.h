#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DCCInteractable.h"
#include "DCCLootBox.generated.h"

class UStaticMeshComponent;

/** A box lying in the world (boss drop). Interact to pick it up into your inventory; open it later in a safe room. */
UCLASS()
class ADCCLootBox : public AActor, public IDCCInteractable
{
	GENERATED_BODY()
public:
	ADCCLootBox();

	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY(EditAnywhere, Replicated) FName ItemId = FName("BronzeBox");

	virtual FString GetInteractPrompt(const ADCCPlayerController* PC) const override;
	virtual void Interact(ADCCPlayerController* PC) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
