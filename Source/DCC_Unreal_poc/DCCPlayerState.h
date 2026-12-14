#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerState.h"
#include "DCCTypes.h"
#include "DCCPlayerState.generated.h"

/** Persistent crawler data: level, xp, achievements, inventory. All mutation is server-side. */
UCLASS()
class ADCCPlayerState : public APlayerState
{
	GENERATED_BODY()
public:
	UPROPERTY(Replicated, BlueprintReadOnly) int32 CrawlerNumber = 0;
	UPROPERTY(Replicated, BlueprintReadOnly) int32 CrawlerLevel = 1;
	UPROPERTY(Replicated, BlueprintReadOnly) int32 XP = 0;
	UPROPERTY(Replicated, BlueprintReadOnly) int32 BossStars = 0;
	UPROPERTY(Replicated, BlueprintReadOnly) int32 MapsFound = 0;
	UPROPERTY(Replicated, BlueprintReadOnly) bool bInSafeRoom = false;
	UPROPERTY(Replicated, BlueprintReadOnly) TArray<FName> Achievements;
	UPROPERTY(Replicated, BlueprintReadOnly) TArray<FDCCItemStack> Inventory;

	int32 XPForNextLevel() const { return 100 * CrawlerLevel; }
	float GetMaxHealthForLevel() const { return 150.f + 15.f * (CrawlerLevel - 1); }
	float GetAttackDamage() const { return 20.f + 2.f * (CrawlerLevel - 1); }

	void AddXP(int32 Amount);
	bool AwardAchievement(FName Id);
	bool HasAchievement(FName Id) const { return Achievements.Contains(Id); }
	void AddItem(FName Id, int32 Count);
	bool ConsumeItem(FName Id, int32 Count = 1);
	int32 GetItemCount(FName Id) const;
	void Toast(const FString& Title, const FString& Body, FLinearColor Color = FLinearColor::White, float Duration = 5.f);

	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
