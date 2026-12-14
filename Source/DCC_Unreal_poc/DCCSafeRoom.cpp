#include "DCCSafeRoom.h"
#include "DCCPlayerState.h"
#include "DCCStatsComponent.h"
#include "Components/BoxComponent.h"
#include "GameFramework/Pawn.h"

ADCCSafeRoom::ADCCSafeRoom()
{
	PrimaryActorTick.bCanEverTick = true;
	Zone = CreateDefaultSubobject<UBoxComponent>(TEXT("Zone"));
	SetRootComponent(Zone);
	Zone->SetBoxExtent(FVector(500.f, 400.f, 250.f));
	Zone->SetCollisionProfileName(TEXT("OverlapOnlyPawn"));
	// Pure trigger: must not block the camera boom or visibility traces, only report pawn overlaps.
	Zone->SetCollisionResponseToAllChannels(ECR_Ignore);
	Zone->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	Zone->SetGenerateOverlapEvents(true);
}

static ADCCPlayerState* StateOf(AActor* Other)
{
	const APawn* P = Cast<APawn>(Other);
	return P ? P->GetPlayerState<ADCCPlayerState>() : nullptr;
}

void ADCCSafeRoom::OnBegin(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	if (!HasAuthority()) { return; }
	if (ADCCPlayerState* PS = StateOf(Other))
	{
		PS->bInSafeRoom = true;
		PS->Toast(TEXT("Entering Safe Room"), TEXT("Monsters ignore you here. You heal. Press B to open boxes."), FLinearColor(0.4f, 0.8f, 1.f));
		PS->AwardAchievement(FName("SafeAtLast"));
	}
}

void ADCCSafeRoom::OnEnd(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32)
{
	if (!HasAuthority()) { return; }
	if (ADCCPlayerState* PS = StateOf(Other))
	{
		PS->bInSafeRoom = false;
		PS->Toast(TEXT("Leaving Safe Room"), TEXT("Be careful out there."), FLinearColor(1.f, 0.6f, 0.3f), 3.f);
	}
}

void ADCCSafeRoom::BeginPlay()
{
	Super::BeginPlay();
	if (HasAuthority())
	{
		Zone->OnComponentBeginOverlap.AddDynamic(this, &ADCCSafeRoom::OnBegin);
		Zone->OnComponentEndOverlap.AddDynamic(this, &ADCCSafeRoom::OnEnd);
	}
}

void ADCCSafeRoom::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!HasAuthority()) { return; }
	TArray<AActor*> Inside;
	Zone->GetOverlappingActors(Inside, APawn::StaticClass());
	for (AActor* A : Inside)
	{
		if (UDCCStatsComponent* S = A->FindComponentByClass<UDCCStatsComponent>()) { S->Heal(HealPerSecond * DeltaSeconds); }
	}
}
