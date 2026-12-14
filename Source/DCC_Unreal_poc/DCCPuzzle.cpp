#include "DCCPuzzle.h"
#include "DCCPlayerController.h"
#include "DCCPlayerState.h"
#include "Components/PointLightComponent.h"
#include "Components/BoxComponent.h"
#include "Components/TextRenderComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/Controller.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "GameFramework/GameStateBase.h"
#include "Net/UnrealNetwork.h"
#include "UObject/ConstructorHelpers.h"

// ---------------------------------------------------------------- door
ADCCPuzzleDoor::ADCCPuzzleDoor()
{
	bReplicates = true;
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded()) { Mesh->SetStaticMesh(Cube.Object); }
	Mesh->SetCollisionProfileName(TEXT("BlockAll"));
	Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Mesh->SetHiddenInGame(true);
	Visual = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Visual"));
	Visual->SetupAttachment(Mesh);
	Visual->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ADCCPuzzleDoor::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCPuzzleDoor, bSolved);
	DOREPLIFETIME(ADCCPuzzleDoor, Progress);
	DOREPLIFETIME(ADCCPuzzleDoor, WindowLeft);
}

void ADCCPuzzleDoor::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!HasAuthority() || bSolved) { return; }
	if (Progress > 0)
	{
		WindowLeft = FMath::Max(0.f, float(Deadline - GetWorld()->GetTimeSeconds()));
		if (WindowLeft <= 0.f)
		{
			Progress = 0;
			Announce(TEXT("The glyphs fade"), TEXT("You were too slow. The light drains from the plates. Begin again."), FLinearColor(1.f, 0.45f, 0.35f));
		}
	}
	else { WindowLeft = 0.f; }
}

void ADCCPuzzleDoor::BeginPlay()
{
	Super::BeginPlay();
	ApplyState();
}

void ADCCPuzzleDoor::OnRep_Solved() { ApplyState(); }

void ADCCPuzzleDoor::ApplyState()
{
	SetActorEnableCollision(!bSolved);
	SetActorHiddenInGame(bSolved);
}

void ADCCPuzzleDoor::Announce(const FString& Title, const FString& Body, FLinearColor Color)
{
	if (AGameStateBase* GS = GetWorld()->GetGameState())
	{
		for (APlayerState* PS : GS->PlayerArray)
		{
			if (ADCCPlayerState* D = Cast<ADCCPlayerState>(PS)) { D->Toast(Title, Body, Color, 5.f); }
		}
	}
}

bool ADCCPuzzleDoor::Submit(FName Glyph, ADCCPlayerController* PC)
{
	if (!HasAuthority() || bSolved || Solution.Num() == 0) { return bSolved; }
	if (Solution[Progress] == Glyph)
	{
		++Progress;
		Deadline = GetWorld()->GetTimeSeconds() + WindowSeconds;
		WindowLeft = WindowSeconds;
		if (Progress >= Solution.Num())
		{
			bSolved = true;
			ApplyState();
			Announce(TEXT("The door unseals"), TEXT("Stone grinds aside. The way is open."), FLinearColor(0.5f, 1.f, 0.6f));
			if (AGameStateBase* GS = GetWorld()->GetGameState())
			{
				for (APlayerState* PS : GS->PlayerArray)
				{
					if (ADCCPlayerState* D = Cast<ADCCPlayerState>(PS)) { D->AwardAchievement(FName("PuzzleSolved")); }
				}
			}
			return true;
		}
		Announce(TEXT("The glyph glows"), FString::Printf(TEXT("%s has woken (%d of %d). Wake the next within %d seconds."), *Glyph.ToString(), Progress, Solution.Num(), FMath::RoundToInt(WindowSeconds)), FLinearColor(1.f, 0.85f, 0.4f));
	}
	else
	{
		Progress = (Solution[0] == Glyph) ? 1 : 0;
		Announce(TEXT("The glyphs go dark"), TEXT("That plate was not next. The light drains away. Begin again."), FLinearColor(1.f, 0.45f, 0.35f));
	}
	return false;
}

// ---------------------------------------------------------------- glyph
ADCCPuzzleGlyph::ADCCPuzzleGlyph()
{
	bReplicates = true;
	PrimaryActorTick.bCanEverTick = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cyl(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (Cyl.Succeeded()) { Mesh->SetStaticMesh(Cyl.Object); }
	Mesh->SetRelativeScale3D(FVector(1.6f, 1.6f, 0.04f));
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);   // a plate in the floor: you walk onto it
	Trigger = CreateDefaultSubobject<UBoxComponent>(TEXT("Trigger"));
	Trigger->SetupAttachment(Mesh);
	Trigger->SetBoxExtent(FVector(45.f, 45.f, 1500.f));
	Trigger->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	Trigger->SetCollisionResponseToAllChannels(ECR_Ignore);
	Trigger->SetCollisionResponseToChannel(ECC_Pawn, ECR_Overlap);
	Label = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Label"));
	Label->SetupAttachment(RootComponent);
	Label->SetWorldSize(48.f);
	Label->SetHorizontalAlignment(EHTA_Center);
	Label->SetVerticalAlignment(EVRTA_TextCenter);
	Label->SetTextRenderColor(FColor(255, 215, 120));
	Label->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));
	Glow->SetupAttachment(RootComponent);
	Glow->SetRelativeLocation(FVector(0.f, 0.f, 70.f));
	Glow->SetIntensity(250.f);
	Glow->SetAttenuationRadius(380.f);
	Glow->SetCastShadows(false);
	Glow->SetLightColor(FLinearColor(0.3f, 0.5f, 1.f));
}

void ADCCPuzzleGlyph::BeginPlay()
{
	Super::BeginPlay();
	Label->SetText(FText::FromString(GlyphName.ToString().ToUpper()));
	Label->SetWorldRotation(FRotator(90.f, 0.f, 0.f));
	Label->SetWorldLocation(GetActorLocation() + FVector(0.f, 0.f, 9.f));
	Label->SetWorldScale3D(FVector(1.f));
}

void ADCCPuzzleGlyph::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCPuzzleGlyph, HoldFraction);
}

void ADCCPuzzleGlyph::Interact(ADCCPlayerController* PC)
{
	if (!HasAuthority() || !PC) { return; }
	for (TActorIterator<ADCCPuzzleDoor> It(GetWorld()); It; ++It)
	{
		if (It->PuzzleId == PuzzleId) { It->Submit(GlyphName, PC); return; }
	}
}

void ADCCPuzzleGlyph::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!Door)
	{
		for (TActorIterator<ADCCPuzzleDoor> It(GetWorld()); It; ++It) { if (It->PuzzleId == PuzzleId) { Door = *It; break; } }
		if (!Door) { return; }
	}
	const int32 Idx = Door->Solution.IndexOfByKey(GlyphName);
	const bool bActive = Door->bSolved || (Idx != INDEX_NONE && Idx < Door->Progress);

	if (HasAuthority())
	{
		bool bStanding = false;
		if (!bActive && !Door->bSolved)
		{
			TArray<AActor*> Over;
			Trigger->GetOverlappingActors(Over, APawn::StaticClass());
			for (AActor* A : Over)
			{
				if (const APawn* P = Cast<APawn>(A)) { if (Cast<APlayerController>(P->GetController())) { bStanding = true; break; } }
			}
		}
		if (bStanding)
		{
			HoldFraction = FMath::Min(1.f, HoldFraction + DeltaSeconds / FMath::Max(0.1f, HoldSeconds));
			if (HoldFraction >= 1.f)
			{
				HoldFraction = 0.f;
				Door->Submit(GlyphName, nullptr);
			}
		}
		else { HoldFraction = FMath::Max(0.f, HoldFraction - DeltaSeconds * 1.5f); }
	}

	FLinearColor C; float I;
	if (Door->bSolved) { C = FLinearColor(0.4f, 1.f, 0.5f); I = 450.f; }
	else if (bActive)
	{
		const float Pulse = (Door->WindowLeft < 4.f) ? (0.5f + 0.5f * FMath::Sin(GetWorld()->GetTimeSeconds() * 14.f)) : 1.f;   // flickers when about to fade
		C = FLinearColor(1.f, 0.75f, 0.25f); I = 700.f * Pulse + 150.f;
	}
	else
	{
		C = FMath::Lerp(FLinearColor(0.25f, 0.45f, 1.f), FLinearColor(1.f, 0.9f, 0.6f), HoldFraction);
		I = 220.f + 500.f * HoldFraction;
	}
	Glow->SetLightColor(C);
	Glow->SetIntensity(I);
	Label->SetTextRenderColor(bActive ? FColor(255, 220, 110) : FColor(110, 150, 230));
}

// ---------------------------------------------------------------- plaque
ADCCPlaque::ADCCPlaque()
{
	bReplicates = true;
	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded()) { Mesh->SetStaticMesh(Cube.Object); }
	Mesh->SetRelativeScale3D(FVector(0.08f, 0.9f, 0.7f));
	Mesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
	Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
}

void ADCCPlaque::Interact(ADCCPlayerController* PC)
{
	if (!HasAuthority() || !PC) { return; }
	if (ADCCPlayerState* PS = PC->GetPlayerState<ADCCPlayerState>()) { PS->Toast(Title, Text, FLinearColor(0.9f, 0.85f, 0.6f), 16.f); }
}
