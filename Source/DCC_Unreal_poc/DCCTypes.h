#pragma once

#include "CoreMinimal.h"
#include "DCCTypes.generated.h"

USTRUCT(BlueprintType)
struct FDCCItemStack
{
	GENERATED_BODY()
	UPROPERTY(BlueprintReadWrite) FName Id;
	UPROPERTY(BlueprintReadWrite) int32 Count = 0;
};

/** Static achievement definition (data, not replicated). */
struct FDCCAchievementDef
{
	FName Id;
	FString Title;
	FString Description;
	int32 XP = 0;
	FName BoxItem;   // item id granted (e.g. BronzeBox), NAME_None for none
	int32 BoxCount = 0;
};

namespace DCC
{
	const FName BronzeBox(TEXT("BronzeBox"));
	const FName HealthPotion(TEXT("HealthPotion"));
	const FName Torch(TEXT("Torch"));
	const FName Gold(TEXT("Gold"));
	const FName RingCon(TEXT("RingOfConstitution"));

	const FDCCAchievementDef* FindAchievement(FName Id);
	FString ItemDisplayName(FName Id);
}
