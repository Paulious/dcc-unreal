#include "DCCTypes.h"

namespace DCC
{
	static const TArray<FDCCAchievementDef>& Defs()
	{
		static const TArray<FDCCAchievementDef> D = {
			{ FName("CrawlerRegistered"), TEXT("Welcome, Crawler"), TEXT("You entered the World Dungeon."), 10, NAME_None, 0 },
			{ FName("TutorialGuild"), TEXT("Tutorial Guild Graduate"), TEXT("You listened to the Guildmaster. A rare event."), 25, DCC::BronzeBox, 1 },
			{ FName("FirstBlood"), TEXT("First Blood"), TEXT("You killed your first monster."), 15, NAME_None, 0 },
			{ FName("SafeAtLast"), TEXT("Safe at Last"), TEXT("You found a safe room."), 15, NAME_None, 0 },
			{ FName("BoxOpened"), TEXT("Pandora's Bronze Box"), TEXT("You opened a loot box."), 15, NAME_None, 0 },
			{ FName("PuzzleSolved"), TEXT("Riddle Solved"), TEXT("You answered the stone's riddle."), 40, DCC::BronzeBox, 1 },
			{ FName("NeighbourhoodBoss"), TEXT("Neighbourhood Boss Slain"), TEXT("You killed a neighbourhood boss."), 100, DCC::BronzeBox, 1 },
		};
		return D;
	}

	const FDCCAchievementDef* FindAchievement(FName Id)
	{
		for (const FDCCAchievementDef& D : Defs())
		{
			if (D.Id == Id) { return &D; }
		}
		return nullptr;
	}

	FString ItemDisplayName(FName Id)
	{
		if (Id == BronzeBox) { return TEXT("Bronze Box"); }
		if (Id == HealthPotion) { return TEXT("Health Potion"); }
		if (Id == Torch) { return TEXT("Torch"); }
		if (Id == Gold) { return TEXT("Gold Coins"); }
		if (Id == RingCon) { return TEXT("Ring of Constitution +1"); }
		return Id.ToString();
	}
}
