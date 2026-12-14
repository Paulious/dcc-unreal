#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DCCInteractable.h"
#include "DCCGuildmaster.generated.h"

class UStaticMeshComponent;

/** Tutorial Guild NPC. Explains the basics once and grants the first achievement and box. */
UCLASS()
class ADCCGuildmaster : public AActor, public IDCCInteractable
{
	GENERATED_BODY()
public:
	ADCCGuildmaster();
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Body;

	virtual FString GetInteractPrompt(const ADCCPlayerController* PC) const override { return TEXT("[E] Talk to the Guildmaster"); }
	virtual void Interact(ADCCPlayerController* PC) override;
};
