#include "DCCStatsComponent.h"
#include "DCCPlayerController.h"
#include "GameFramework/Controller.h"
#include "GameFramework/Pawn.h"
#include "Net/UnrealNetwork.h"

UDCCStatsComponent::UDCCStatsComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
	SetIsReplicatedByDefault(true);
}

void UDCCStatsComponent::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(UDCCStatsComponent, MaxHealth);
	DOREPLIFETIME(UDCCStatsComponent, Health);
	DOREPLIFETIME(UDCCStatsComponent, bDead);
}

void UDCCStatsComponent::BeginPlay()
{
	Super::BeginPlay();
	if (AActor* Owner = GetOwner())
	{
		if (Owner->HasAuthority())
		{
			Health = MaxHealth;
			Owner->OnTakeAnyDamage.AddDynamic(this, &UDCCStatsComponent::HandleAnyDamage);
		}
	}
}

void UDCCStatsComponent::Heal(float Amount)
{
	if (bDead || Amount <= 0.f) { return; }
	Health = FMath::Min(MaxHealth, Health + Amount);
}

void UDCCStatsComponent::SetMaxHealth(float NewMax, bool bFill)
{
	MaxHealth = NewMax;
	Health = bFill ? NewMax : FMath::Min(Health, NewMax);
}

void UDCCStatsComponent::HandleAnyDamage(AActor* DamagedActor, float Damage, const UDamageType* DamageType, AController* InstigatedBy, AActor* DamageCauser)
{
	if (bDead || Damage <= 0.f) { return; }
	if (const APawn* VictimPawn = Cast<APawn>(DamagedActor))
	{
		if (const ADCCPlayerController* PC = Cast<ADCCPlayerController>(VictimPawn->GetController()))
		{
			if (PC->IsProtecting()) { return; }
		}
	}
	if (InstigatedBy) { Attackers.AddUnique(InstigatedBy); }
	Health = FMath::Max(0.f, Health - Damage);
	if (Health <= 0.f)
	{
		bDead = true;
		AActor* Killer = InstigatedBy ? static_cast<AActor*>(InstigatedBy->GetPawn()) : DamageCauser;
		OnDeath.Broadcast(GetOwner(), Killer);
	}
}
