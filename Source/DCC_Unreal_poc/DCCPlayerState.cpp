#include "DCCPlayerState.h"
#include "DCCPlayerController.h"
#include "DCCStatsComponent.h"
#include "DCC_Unreal_poc.h"
#include "GameFramework/Pawn.h"
#include "Net/UnrealNetwork.h"

void ADCCPlayerState::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(ADCCPlayerState, CrawlerNumber);
	DOREPLIFETIME(ADCCPlayerState, CrawlerLevel);
	DOREPLIFETIME(ADCCPlayerState, XP);
	DOREPLIFETIME(ADCCPlayerState, BossStars);
	DOREPLIFETIME(ADCCPlayerState, MapsFound);
	DOREPLIFETIME(ADCCPlayerState, bInSafeRoom);
	DOREPLIFETIME(ADCCPlayerState, Achievements);
	DOREPLIFETIME(ADCCPlayerState, Inventory);
}

void ADCCPlayerState::Toast(const FString& Title, const FString& Body, FLinearColor Color, float Duration)
{
	if (ADCCPlayerController* PC = Cast<ADCCPlayerController>(GetOwningController()))
	{
		PC->ClientToast(Title, Body, Color, Duration);
	}
}

void ADCCPlayerState::AddXP(int32 Amount)
{
	if (!HasAuthority() || Amount <= 0) { return; }
	XP += Amount;
	while (XP >= XPForNextLevel())
	{
		XP -= XPForNextLevel();
		++CrawlerLevel;
		Toast(FString::Printf(TEXT("Level Up! You are now level %d"), CrawlerLevel),
			TEXT("Max health and damage increased."), FLinearColor(1.f, 0.85f, 0.2f), 6.f);
		if (APawn* P = GetPawn())
		{
			if (UDCCStatsComponent* S = P->FindComponentByClass<UDCCStatsComponent>())
			{
				S->SetMaxHealth(GetMaxHealthForLevel(), true);
			}
		}
	}
}

bool ADCCPlayerState::AwardAchievement(FName Id)
{
	if (!HasAuthority() || HasAchievement(Id)) { return false; }
	const FDCCAchievementDef* Def = DCC::FindAchievement(Id);
	if (!Def) { return false; }
	Achievements.Add(Id);
	FString Body = Def->Description;
	if (Def->BoxCount > 0 && !Def->BoxItem.IsNone())
	{
		AddItem(Def->BoxItem, Def->BoxCount);
		Body += FString::Printf(TEXT("  Reward: %d %s"), Def->BoxCount, *DCC::ItemDisplayName(Def->BoxItem));
	}
	Toast(FString::Printf(TEXT("New Achievement! %s"), *Def->Title), Body, FLinearColor(0.4f, 1.f, 0.5f), 6.f);
	UE_LOG(LogDCC, Log, TEXT("%s earned achievement %s"), *GetPlayerName(), *Id.ToString());
	AddXP(Def->XP);
	return true;
}

void ADCCPlayerState::AddItem(FName Id, int32 Count)
{
	if (!HasAuthority() || Count <= 0) { return; }
	for (FDCCItemStack& S : Inventory)
	{
		if (S.Id == Id) { S.Count += Count; return; }
	}
	FDCCItemStack N; N.Id = Id; N.Count = Count;
	Inventory.Add(N);
}

bool ADCCPlayerState::ConsumeItem(FName Id, int32 Count)
{
	if (!HasAuthority()) { return false; }
	for (int32 i = 0; i < Inventory.Num(); ++i)
	{
		if (Inventory[i].Id == Id && Inventory[i].Count >= Count)
		{
			Inventory[i].Count -= Count;
			if (Inventory[i].Count <= 0) { Inventory.RemoveAt(i); }
			return true;
		}
	}
	return false;
}

int32 ADCCPlayerState::GetItemCount(FName Id) const
{
	for (const FDCCItemStack& S : Inventory)
	{
		if (S.Id == Id) { return S.Count; }
	}
	return 0;
}
