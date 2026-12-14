#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "DCCInteractable.generated.h"

class ADCCPlayerController;

UINTERFACE(MinimalAPI)
class UDCCInteractable : public UInterface
{
	GENERATED_BODY()
};

/** Anything the player can use with the Interact key. Server executes Interact. */
class IDCCInteractable
{
	GENERATED_BODY()
public:
	virtual FString GetInteractPrompt(const ADCCPlayerController* PC) const = 0;
	virtual bool CanInteract(const ADCCPlayerController* PC) const { return true; }
	virtual void Interact(ADCCPlayerController* PC) = 0;
};
