#include "DCCLootBox.h"
#include "DCCPlayerController.h"
#include "DCCPlayerState.h"
#include "DCCTypes.h"
#include "Components/StaticMeshComponent.h"
#include "Net/UnrealNetwork.h"
#include "UObject/ConstructorHelpers.h"

ADCCLootBox::ADCCLootBox()
{
	bReplicates = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded()) { Mesh->SetStaticMesh(Cube.Object); }
	Mesh->SetWorldScale3D(FVector(0.8f, 0.5f, 0.5f));
	Mesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Mesh->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
}

void ADCCLootBox::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCLootBox, ItemId);
}

FString ADCCLootBox::GetInteractPrompt(const ADCCPlayerController* PC) const
{
	return FString::Printf(TEXT("[E] Pick up %s"), *DCC::ItemDisplayName(ItemId));
}

void ADCCLootBox::Interact(ADCCPlayerController* PC)
{
	if (!HasAuthority() || !PC) { return; }
	if (ADCCPlayerState* PS = PC->GetPlayerState<ADCCPlayerState>())
	{
		PS->AddItem(ItemId, 1);
		PS->Toast(FString::Printf(TEXT("Picked up: %s"), *DCC::ItemDisplayName(ItemId)),
			TEXT("Boxes can only be opened inside a safe room. Press B there."), FLinearColor(1.f, 0.7f, 0.3f));
	}
	Destroy();
}
