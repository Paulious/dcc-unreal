#include "DCCBossRoom.h"
#include "DCCBoss.h"
#include "DCCLootBox.h"
#include "DCCPlayerState.h"
#include "DCCStatsComponent.h"
#include "DCC_Unreal_poc.h"
#include "Components/BoxComponent.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"

ADCCBossRoom::ADCCBossRoom()
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = true;
	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	SetRootComponent(Trigger);
	Trigger->SetBoxExtent(FVector(1000.f, 900.f, 300.f));
	Trigger->SetCollisionProfileName(TEXT("OverlapOnlyPawn"));
	// Pure trigger: must not block the camera boom or visibility traces, only report pawn overlaps.
	Trigger->SetCollisionResponseToAllChannels(ECR_Ignore);
	Trigger->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	Trigger->SetGenerateOverlapEvents(true);
	BossSpawn = CreateDefaultSubobject<USceneComponent>(TEXT("BossSpawn"));
	BossSpawn->SetupAttachment(Trigger);
	BossSpawn->SetRelativeLocation(FVector(0.f, 0.f, -150.f));
	BossClass = ADCCBoss::StaticClass();
	RewardBoxClass = ADCCLootBox::StaticClass();
}

void ADCCBossRoom::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCBossRoom, State);
	DOREPLIFETIME(ADCCBossRoom, Boss);
}

void ADCCBossRoom::BeginPlay()
{
	Super::BeginPlay();
	TArray<AActor*> Found;
	UGameplayStatics::GetAllActorsWithTag(this, DoorTag, Found);
	for (AActor* A : Found) { Doors.Add(A); }
	ApplyDoors();
	if (HasAuthority()) { Trigger->OnComponentBeginOverlap.AddDynamic(this, &ADCCBossRoom::OnTriggerBegin); }
}

void ADCCBossRoom::OnRep_State() { ApplyDoors(); }

void ADCCBossRoom::ApplyDoors()
{
	const bool bLocked = DoorsLocked();
	for (const TWeakObjectPtr<AActor>& D : Doors)
	{
		if (AActor* A = D.Get())
		{
			A->SetActorEnableCollision(bLocked);
			A->SetActorHiddenInGame(!bLocked);
		}
	}
}

void ADCCBossRoom::Announce(const FString& Title, const FString& Body, FLinearColor Color)
{
	if (AGameStateBase* GS = GetWorld()->GetGameState())
	{
		for (APlayerState* PS : GS->PlayerArray)
		{
			if (ADCCPlayerState* D = Cast<ADCCPlayerState>(PS)) { D->Toast(Title, Body, Color, 6.f); }
		}
	}
}

int32 ADCCBossRoom::CountLivingCrawlersInside() const
{
	TArray<AActor*> In;
	Trigger->GetOverlappingActors(In, APawn::StaticClass());
	int32 N = 0;
	for (AActor* A : In)
	{
		const APawn* P = Cast<APawn>(A);
		const UDCCStatsComponent* S = A->FindComponentByClass<UDCCStatsComponent>();
		if (P && P->GetPlayerState() && (!S || !S->bDead)) { ++N; }
	}
	return N;
}

void ADCCBossRoom::OnTriggerBegin(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	const APawn* P = Cast<APawn>(Other);
	if (!HasAuthority() || State != EDCCBossRoomState::Idle || !P || !P->GetPlayerState()) { return; }
	if (!GetWorldTimerManager().IsTimerActive(LockTimer))
	{
		GetWorldTimerManager().SetTimer(LockTimer, this, &ADCCBossRoom::Activate, LockDelay, false);
	}
}

void ADCCBossRoom::Activate()
{
	if (!HasAuthority() || State != EDCCBossRoomState::Idle) { return; }
	if (CountLivingCrawlersInside() == 0) { return; }   // everybody stepped back out during the grace period
	FActorSpawnParameters P;
	P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
	Boss = GetWorld()->SpawnActor<ADCCBoss>(BossClass ? BossClass.Get() : ADCCBoss::StaticClass(), BossSpawn->GetComponentTransform(), P);
	if (!Boss) { return; }
	Boss->OnKilled.AddUObject(this, &ADCCBossRoom::HandleBossKilled);
	State = EDCCBossRoomState::Active;
	EmptySince = -1.f;
	ApplyDoors();
	Announce(TEXT("BOSS BATTLE"), FString::Printf(TEXT("%s: %s. The doors have locked."), *NeighbourhoodName, *Boss->DisplayName), FLinearColor::Red);
	UE_LOG(LogDCC, Log, TEXT("Boss room %s activated"), *GetName());
}

void ADCCBossRoom::HandleBossKilled(ADCCEnemy* Dead)
{
	if (!HasAuthority()) { return; }
	State = EDCCBossRoomState::Cleared;
	ApplyDoors();

	if (const UDCCStatsComponent* S = Dead ? Dead->Stats.Get() : nullptr)
	{
		for (const TWeakObjectPtr<AController>& C : S->Attackers)
		{
			if (!C.IsValid()) { continue; }
			if (ADCCPlayerState* PS = C->GetPlayerState<ADCCPlayerState>())
			{
				PS->BossStars += 1;
				PS->MapsFound += 1;
				PS->AwardAchievement(FName("NeighbourhoodBoss"));
				PS->Toast(FString::Printf(TEXT("Map acquired: %s"), *NeighbourhoodName),
					FString::Printf(TEXT("You earned a bronze star (total %d)."), PS->BossStars), FLinearColor(0.6f, 0.8f, 1.f), 7.f);
			}
		}
	}
	if (RewardBoxClass)
	{
		FActorSpawnParameters P;
		P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
		GetWorld()->SpawnActor<ADCCLootBox>(RewardBoxClass, BossSpawn->GetComponentLocation() + FVector(0, 0, 40), FRotator::ZeroRotator, P);
	}
	Announce(TEXT("Boss defeated"), TEXT("The doors are open. Its loot stays here for any crawler."), FLinearColor(1.f, 0.85f, 0.2f));
}

void ADCCBossRoom::ResetRoom()
{
	if (Boss) { Boss->Destroy(); Boss = nullptr; }
	State = EDCCBossRoomState::Idle;
	EmptySince = -1.f;
	ApplyDoors();
	Announce(TEXT("The room resets"), TEXT("Everyone inside fell. The boss is waiting again."), FLinearColor(1.f, 0.5f, 0.2f));
}

void ADCCBossRoom::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!HasAuthority() || State != EDCCBossRoomState::Active) { return; }
	if (CountLivingCrawlersInside() == 0)
	{
		if (EmptySince < 0.f) { EmptySince = GetWorld()->GetTimeSeconds(); }
		else if (GetWorld()->GetTimeSeconds() - EmptySince >= ResetDelay) { ResetRoom(); }
	}
	else { EmptySince = -1.f; }
}
