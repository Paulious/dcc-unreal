#include "DCCEnemy.h"
#include "DCCStatsComponent.h"
#include "DCCPlayerState.h"
#include "DCC_Unreal_poc.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimSequence.h"
#include "Engine/SkeletalMesh.h"
#include "Net/UnrealNetwork.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameStateBase.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

ADCCEnemy::ADCCEnemy()
{
	PrimaryActorTick.bCanEverTick = true;
	bReplicates = true;
	SetReplicateMovement(true);

	Stats = CreateDefaultSubobject<UDCCStatsComponent>(TEXT("Stats"));
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	Body->SetupAttachment(GetCapsuleComponent());
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Body->SetVisibility(false);   // legacy placeholder cylinder, no longer used

	static ConstructorHelpers::FObjectFinder<USkeletalMesh> GobMesh(TEXT("/Game/DCC/Goblin/Mesh/SK_Goblin.SK_Goblin"));
	static ConstructorHelpers::FObjectFinder<UAnimSequence> GIdle(TEXT("/Game/DCC/Goblin/Anims/Gob_MM_Idle.Gob_MM_Idle"));
	static ConstructorHelpers::FObjectFinder<UAnimSequence> GJog(TEXT("/Game/DCC/Goblin/Anims/Gob_MF_Unarmed_Jog_Fwd.Gob_MF_Unarmed_Jog_Fwd"));
	static ConstructorHelpers::FObjectFinder<UAnimSequence> GAtk1(TEXT("/Game/DCC/Goblin/Anims/Gob_MM_Attack_01.Gob_MM_Attack_01"));
	static ConstructorHelpers::FObjectFinder<UAnimSequence> GAtk2(TEXT("/Game/DCC/Goblin/Anims/Gob_MM_Attack_02.Gob_MM_Attack_02"));
	static ConstructorHelpers::FObjectFinder<UAnimSequence> GDeath(TEXT("/Game/DCC/Goblin/Anims/Gob_MM_Death_Front_01.Gob_MM_Death_Front_01"));
	if (GobMesh.Succeeded()) { GetMesh()->SetSkeletalMesh(GobMesh.Object); }
	if (GIdle.Succeeded()) { AnimIdle = GIdle.Object; }
	if (GJog.Succeeded()) { AnimJog = GJog.Object; }
	if (GAtk1.Succeeded()) { AnimAttack1 = GAtk1.Object; }
	if (GAtk2.Succeeded()) { AnimAttack2 = GAtk2.Object; }
	if (GDeath.Succeeded()) { AnimDeath = GDeath.Object; }
	GetMesh()->SetAnimationMode(EAnimationMode::AnimationSingleNode);
	GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetMesh()->SetRelativeRotation(FRotator(0.f, -90.f, 0.f));
	GetMesh()->SetRelativeLocation(FVector(0.f, 0.f, -65.f));
	GetMesh()->SetRelativeScale3D(FVector(MeshScale));
	GetMesh()->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;

	GetCapsuleComponent()->InitCapsuleSize(35.f, 65.f);

	Weapon = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Weapon"));
	Weapon->SetupAttachment(GetMesh(), TEXT("hand_r"));
	Weapon->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Weapon->SetCastShadow(false);
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->bRunPhysicsWithNoController = true;
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	GetCharacterMovement()->RotationRate = FRotator(0.f, 360.f, 0.f);
	AutoPossessAI = EAutoPossessAI::Disabled;
}

void ADCCEnemy::BeginPlay()
{
	Super::BeginPlay();
	// The enemy card reads the first actor tag. Placed goblins can set their own. Others use their display name.
	if (Tags.Num() == 0 && !DisplayName.IsEmpty()) { Tags.Add(FName(*DisplayName)); }
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed;
	if (bFitToScale)
	{
		const float R = MeshScale / 1.15f;   // the constructor values are laid out for 1.15
		GetCapsuleComponent()->SetCapsuleSize(35.f * R, 65.f * R);
		GetMesh()->SetRelativeScale3D(FVector(MeshScale));
		GetMesh()->SetRelativeLocation(FVector(0.f, 0.f, -65.f * R));
	}
	if (WeaponMesh)
	{
		Weapon->SetStaticMesh(WeaponMesh);
		Weapon->SetRelativeLocation(WeaponOffset);
		Weapon->SetRelativeRotation(WeaponRotation);
		Weapon->SetRelativeScale3D(FVector(WeaponScale));
	}
	if (UMaterialInterface* M = GetMesh()->GetMaterial(0))
	{
		UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, this);
		D->SetVectorParameterValue(TEXT("Tint"), BodyColor);
		D->SetScalarParameterValue(TEXT("TintStrength"), TintStrength);
		GetMesh()->SetMaterial(0, D);
	}
	if (HasAuthority())
	{
		Stats->SetMaxHealth(MaxHealth, true);
		Stats->OnDeath.AddDynamic(this, &ADCCEnemy::HandleDeath);
	}
}

void ADCCEnemy::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCEnemy, AttackSeq);
}

void ADCCEnemy::OnRep_AttackSeq() { PlayAttackAnim(); }

void ADCCEnemy::PlayAttackAnim()
{
	UAnimSequence* A = (AttackSeq & 1) ? AnimAttack2.Get() : AnimAttack1.Get();
	if (!A) { return; }
	AttackAnimEnd = GetWorld()->GetTimeSeconds() + A->GetPlayLength();
	AnimState = 255;   // force the new clip to start
	GetMesh()->PlayAnimation(A, false);
	AnimState = 3;
}

void ADCCEnemy::UpdateAnimation()
{
	if (!GetMesh() || !GetMesh()->GetSkeletalMeshAsset()) { return; }
	uint8 Want;
	if (Stats->bDead) { Want = 4; }
	else if (GetWorld()->GetTimeSeconds() < AttackAnimEnd) { Want = 3; }
	else { Want = (GetVelocity().Size2D() > 40.f) ? 2 : 1; }
	if (Want == AnimState) { return; }
	AnimState = Want;
	switch (Want)
	{
	case 1: if (AnimIdle) { GetMesh()->PlayAnimation(AnimIdle, true); } break;
	case 2: if (AnimJog) { GetMesh()->PlayAnimation(AnimJog, true); } break;
	case 4: if (AnimDeath) { GetMesh()->PlayAnimation(AnimDeath, false); } break;
	default: break;
	}
}

void ADCCEnemy::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UpdateAnimation();
	if (HasAuthority() && !Stats->bDead) { ServerThink(DeltaSeconds); }
}

APawn* ADCCEnemy::FindTarget() const
{
	AGameStateBase* GS = GetWorld() ? GetWorld()->GetGameState() : nullptr;
	if (!GS) { return nullptr; }
	APawn* Best = nullptr;
	float BestDist = AggroRadius;
	for (APlayerState* PS : GS->PlayerArray)
	{
		const ADCCPlayerState* D = Cast<ADCCPlayerState>(PS);
		APawn* P = PS ? PS->GetPawn() : nullptr;
		if (!P || (D && D->bInSafeRoom)) { continue; }
		const UDCCStatsComponent* S = P->FindComponentByClass<UDCCStatsComponent>();
		if (S && S->bDead) { continue; }
		const float Dist = FVector::Dist(P->GetActorLocation(), GetActorLocation());
		if (Dist < BestDist) { BestDist = Dist; Best = P; }
	}
	return Best;
}

void ADCCEnemy::ServerThink(float DeltaSeconds)
{
	APawn* T = FindTarget();
	if (!T) { return; }
	const FVector To = T->GetActorLocation() - GetActorLocation();
	const float Dist2D = To.Size2D();
	if (Dist2D > AttackRange)
	{
		AddMovementInput(To.GetSafeNormal2D(), 1.f);
	}
	else if (GetWorld()->GetTimeSeconds() - LastAttackTime >= AttackCooldown)
	{
		LastAttackTime = GetWorld()->GetTimeSeconds();
		++AttackSeq;
		PlayAttackAnim();
		UGameplayStatics::ApplyDamage(T, AttackDamage, GetController(), this, UDamageType::StaticClass());
	}
}

void ADCCEnemy::HandleDeath(AActor* Victim, AActor* Killer)
{
	GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetCharacterMovement()->DisableMovement();

	for (const TWeakObjectPtr<AController>& C : Stats->Attackers)
	{
		if (!C.IsValid()) { continue; }
		if (ADCCPlayerState* PS = C->GetPlayerState<ADCCPlayerState>())
		{
			PS->AddXP(XPReward);
			PS->AwardAchievement(FName("FirstBlood"));
		}
	}
	OnKilled.Broadcast(this);
	SetLifeSpan(4.f);
}
