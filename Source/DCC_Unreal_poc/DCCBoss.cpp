#include "DCCBoss.h"
#include "DCCStatsComponent.h"
#include "DCCPlayerState.h"
#include "DCC_Unreal_poc.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "DrawDebugHelpers.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/GameplayStatics.h"
#include "Net/UnrealNetwork.h"

ADCCBoss::ADCCBoss()
{
	DisplayName = TEXT("The Street Warden");
	MaxHealth = 800.f;
	AttackDamage = 14.f;
	AttackCooldown = 1.5f;
	AttackRange = 220.f;
	MoveSpeed = 300.f;
	XPReward = 150;
	AggroRadius = 3000.f;
	BodyColor = FLinearColor(1.0f, 0.18f, 0.12f);
	TintStrength = 0.85f;
	MeshScale = 3.0f;
	bFitToScale = false;
	GetMesh()->SetRelativeScale3D(FVector(MeshScale));
	GetMesh()->SetRelativeLocation(FVector(0.f, 0.f, -170.f));
	GetCapsuleComponent()->InitCapsuleSize(90.f, 170.f);

	// Warm glow so the boss is readable against the torches instead of a silhouette.
	UPointLightComponent* Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("BossGlow"));
	Glow->SetupAttachment(GetCapsuleComponent());
	Glow->SetRelativeLocation(FVector(260.f, 0.f, 120.f));
	Glow->SetIntensity(2500.f);
	Glow->SetAttenuationRadius(650.f);
	Glow->SetLightColor(FLinearColor(1.f, 0.7f, 0.5f));
	Glow->SetCastShadows(false);
}

void ADCCBoss::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCBoss, bEnraged);
}

void ADCCBoss::ServerThink(float DeltaSeconds)
{
	if (!bEnraged && Stats->GetHealthFraction() <= 0.5f)
	{
		bEnraged = true;
		MoveSpeed *= 1.3f;
		GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
		SlamCooldown = 4.5f;
		if (AGameStateBase* GS = GetWorld()->GetGameState())
		{
			for (APlayerState* PS : GS->PlayerArray)
			{
				if (ADCCPlayerState* D = Cast<ADCCPlayerState>(PS))
				{
					D->Toast(DisplayName + TEXT(" is enraged!"), TEXT("It moves faster and slams more often."), FLinearColor(1.f, 0.4f, 0.1f), 4.f);
				}
			}
		}
	}

	const float Now = GetWorld()->GetTimeSeconds();
	if (!bSlamPending && Now >= NextSlamTime)
	{
		if (APawn* T = FindTarget())
		{
			if (FVector::Dist2D(T->GetActorLocation(), GetActorLocation()) < SlamRadius + 250.f)
			{
				bSlamPending = true;
				const FVector C = GetActorLocation();
				MulticastTelegraph(C, SlamRadius, SlamWindup);
				FTimerDelegate D = FTimerDelegate::CreateUObject(this, &ADCCBoss::DoSlam, C);
				GetWorldTimerManager().SetTimer(SlamTimer, D, SlamWindup, false);
			}
		}
	}
	if (!bSlamPending) { Super::ServerThink(DeltaSeconds); }
}

void ADCCBoss::MulticastTelegraph_Implementation(FVector Center, float Radius, float Seconds)
{
#if !UE_BUILD_SHIPPING
	DrawDebugCircle(GetWorld(), Center + FVector(0, 0, 8), Radius, 48, FColor::Red, false, Seconds, 0, 8.f, FVector(1, 0, 0), FVector(0, 1, 0), false);
#endif
}

void ADCCBoss::DoSlam(FVector Center)
{
	bSlamPending = false;
	NextSlamTime = GetWorld()->GetTimeSeconds() + SlamCooldown;
	if (Stats->bDead) { return; }
	if (AGameStateBase* GS = GetWorld()->GetGameState())
	{
		for (APlayerState* PS : GS->PlayerArray)
		{
			APawn* P = PS ? PS->GetPawn() : nullptr;
			if (P && FVector::Dist2D(P->GetActorLocation(), Center) <= SlamRadius)
			{
				UGameplayStatics::ApplyDamage(P, SlamDamage, GetController(), this, UDamageType::StaticClass());
			}
		}
	}
}
