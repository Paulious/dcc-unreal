#include "DCCGuildmaster.h"
#include "DCCPlayerController.h"
#include "DCCPlayerState.h"
#include "Components/StaticMeshComponent.h"
#include "UObject/ConstructorHelpers.h"

ADCCGuildmaster::ADCCGuildmaster()
{
	bReplicates = true;
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	SetRootComponent(Body);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cyl(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (Cyl.Succeeded()) { Body->SetStaticMesh(Cyl.Object); }
	Body->SetRelativeScale3D(FVector(0.7f, 0.7f, 1.8f));
	Body->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Body->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
}

void ADCCGuildmaster::Interact(ADCCPlayerController* PC)
{
	if (!HasAuthority() || !PC) { return; }
	ADCCPlayerState* PS = PC->GetPlayerState<ADCCPlayerState>();
	if (!PS) { return; }
	PS->Toast(TEXT("Guildmaster"), TEXT("Left mouse or F punches the nearest goblin. Hold right mouse to block. Left Shift dodges. E uses things. B opens a box in a safe room."), FLinearColor::White, 9.f);
	PS->Toast(TEXT("Guildmaster"), TEXT("Neighbourhood bosses lock the door behind you. Dodge the red circles. Kill it for loot and a map."), FLinearColor::White, 9.f);
	PS->AwardAchievement(FName("TutorialGuild"));
}
