#include "DCCGameMode.h"
#include "DCCBoss.h"
#include "DCCBossRoom.h"
#include "DCCEnemy.h"
#include "DCCPuzzle.h"
#include "DCCGameState.h"
#include "DCCGuildmaster.h"
#include "DCCHUD.h"
#include "DCCLootBox.h"
#include "DCCPlayerController.h"
#include "DCCPlayerState.h"
#include "DCCSafeRoom.h"
#include "DCCStatsComponent.h"
#include "DCCTypes.h"
#include "DCC_Unreal_poc.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UObject/ConstructorHelpers.h"

ADCCGameMode::ADCCGameMode()
{
	static ConstructorHelpers::FClassFinder<APawn> PawnBP(TEXT("/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter"));
	if (PawnBP.Succeeded()) { DefaultPawnClass = PawnBP.Class; }
	PlayerControllerClass = ADCCPlayerController::StaticClass();
	PlayerStateClass = ADCCPlayerState::StaticClass();
	GameStateClass = ADCCGameState::StaticClass();
	HUDClass = ADCCHUD::StaticClass();
}

void ADCCGameMode::InitGameState()
{
	Super::InitGameState();
	if (ADCCGameState* GS = GetGameState<ADCCGameState>())
	{
		float Hours = 35.f;
		FParse::Value(FCommandLine::Get(), TEXT("DCCPlayClockHours="), Hours);
		GS->PlayClockTotal = GS->PlayClockRemaining = Hours * 3600.f;
	}
}

void ADCCGameMode::PostLogin(APlayerController* NewPlayer)
{
	Super::PostLogin(NewPlayer);
	ADCCPlayerState* PS = NewPlayer ? NewPlayer->GetPlayerState<ADCCPlayerState>() : nullptr;
	ADCCGameState* GS = GetGameState<ADCCGameState>();
	if (PS && GS) { PS->CrawlerNumber = GS->NextCrawlerNumber++; }

	TWeakObjectPtr<ADCCPlayerState> Weak(PS);
	const bool bExplore = GetWorld() && GetWorld()->GetMapName().Contains(TEXT("HybridWorld_v22"));
	FTimerHandle H;
	GetWorldTimerManager().SetTimer(H, FTimerDelegate::CreateLambda([Weak, bExplore]()
	{
		if (ADCCPlayerState* P = Weak.Get())
		{
			if (bExplore)
			{
				P->Toast(TEXT("The buried city"), FString::Printf(TEXT("You are Crawler #%d. This part of the first floor is empty. Walk it."), P->CrawlerNumber), FLinearColor(1.f, 0.8f, 0.3f), 16.f);
				P->Toast(TEXT("Getting around"), TEXT("Space jumps a gap. At a chest-high ledge, press Space to climb. Blue light is the lower floor. Warm light is a room."), FLinearColor::White, 16.f);
			}
			else
			{
				P->Toast(TEXT("Welcome to the World Dungeon"), FString::Printf(TEXT("You are Crawler #%d. Descend before the level collapses."), P->CrawlerNumber), FLinearColor(1.f, 0.8f, 0.3f), 12.f);
				P->Toast(TEXT("Find the Tutorial Guild"), TEXT("Talk to the Guildmaster near the big building (E)."), FLinearColor::White, 12.f);
			}
			P->AwardAchievement(FName("CrawlerRegistered"));
		}
	}), 1.5f, false);
}

void ADCCGameMode::BeginPlay()
{
	Super::BeginPlay();
	FString StartStr;
	if (FParse::Value(FCommandLine::Get(), TEXT("DCCStart="), StartStr))
	{
		// Debug: -DCCStart=x;y;z;yaw teleports the first player shortly after spawn (used for screenshots).
		TArray<FString> P; StartStr.ParseIntoArray(P, TEXT(";"));  // FParse stops at commas, so values are separated by semicolons
		if (P.Num() >= 3)
		{
			const FVector Where(FCString::Atof(*P[0]), FCString::Atof(*P[1]), FCString::Atof(*P[2]));
			const float Yaw = P.Num() > 3 ? FCString::Atof(*P[3]) : 0.f;
			StartWhere = Where; StartYaw = Yaw; StartTries = 0;
			GetWorldTimerManager().SetTimer(StartTimer, this, &ADCCGameMode::ApplyDebugStart, 2.f, true, 4.f);
		}
	}
	if (FParse::Param(FCommandLine::Get(), TEXT("DCCSelfTest")))
	{
		bSelfTest = true;
		UE_LOG(LogDCC, Log, TEXT("[DCC-SELFTEST] enabled"));
		Next(6.f);
	}
}

bool ADCCGameMode::SetPause(APlayerController* PC, FCanUnpause CanUnpauseDelegate)
{
	// The enemy card pauses play. The headless self test uses world timers, which a pause would freeze.
	if (bSelfTest) { return false; }
	return Super::SetPause(PC, CanUnpauseDelegate);
}

void ADCCGameMode::ApplyDebugStart()
{
	++StartTries;
	if (APlayerController* PC0 = UGameplayStatics::GetPlayerController(GetWorld(), 0))
	{
		if (APawn* Pw = PC0->GetPawn())
		{
			const FVector Before = Pw->GetActorLocation();
			Pw->SetActorLocationAndRotation(StartWhere, FRotator(0.f, StartYaw, 0.f), false, nullptr, ETeleportType::TeleportPhysics);
			UE_LOG(LogTemp, Warning, TEXT("[DCC-POS] try %d before=%s after=%s wanted=%s"), StartTries, *Before.ToString(), *Pw->GetActorLocation().ToString(), *StartWhere.ToString());
			PC0->SetControlRotation(FRotator(-10.f, StartYaw, 0.f));
			// keep re-applying for a few seconds so late spawn adjustments cannot undo it
			if (StartTries == 6 && FParse::Param(FCommandLine::Get(), TEXT("DCCShot")))
			{
				if (APlayerController* SC = UGameplayStatics::GetPlayerController(GetWorld(), 0)) { SC->ConsoleCommand(TEXT("HighResShot 1600x900")); }
			}
			if (StartTries >= 8) { GetWorldTimerManager().ClearTimer(StartTimer); }
			return;
		}
	}
	if (StartTries > 60) { GetWorldTimerManager().ClearTimer(StartTimer); }
}

void ADCCGameMode::Next(float Delay)
{
	GetWorldTimerManager().SetTimer(SelfTestTimer, this, &ADCCGameMode::SelfTestStep, Delay, false);
}

void ADCCGameMode::Check(bool bOk, const FString& What)
{
	(bOk ? Passed : Failed)++;
	UE_LOG(LogDCC, Log, TEXT("[DCC-SELFTEST] %s: %s"), bOk ? TEXT("PASS") : TEXT("FAIL"), *What);
}

void ADCCGameMode::Teleport(AActor* A, const FVector& Where) const
{
	if (A) { A->SetActorLocation(Where, false, nullptr, ETeleportType::TeleportPhysics); }
}

void ADCCGameMode::SelfTestStep()
{
	UWorld* W = GetWorld();
	ADCCPlayerController* PC = Cast<ADCCPlayerController>(UGameplayStatics::GetPlayerController(W, 0));
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	ADCCPlayerState* PS = PC ? PC->GetPlayerState<ADCCPlayerState>() : nullptr;
	ADCCSafeRoom* Safe = nullptr; ADCCGuildmaster* Guild = nullptr; ADCCBossRoom* Room = nullptr;
	for (TActorIterator<ADCCSafeRoom> It(W); It; ++It) { Safe = *It; }
	for (TActorIterator<ADCCGuildmaster> It(W); It; ++It) { Guild = *It; }
	for (TActorIterator<ADCCBossRoom> It(W); It; ++It) { Room = *It; }

	switch (Step++)
	{
	case 0:
		Check(PC && Pawn && PS, TEXT("player controller, pawn and player state exist"));
		Check(Pawn && Pawn->FindComponentByClass<UDCCStatsComponent>(), TEXT("pawn has stats component"));
		Check(Safe && Guild && Room, TEXT("level contains safe room, guildmaster and boss room"));
		if (!(PC && Pawn && PS && Safe && Guild && Room)) { Step = 99; }
		Check(PS && PS->HasAchievement(FName("CrawlerRegistered")), TEXT("welcome achievement granted"));
		Teleport(Pawn, Safe ? Safe->GetActorLocation() : FVector::ZeroVector);
		Next(1.5f); break;
	case 1:
		Check(PS->bInSafeRoom, TEXT("entering safe room sets bInSafeRoom"));
		Check(PS->HasAchievement(FName("SafeAtLast")), TEXT("safe room achievement"));
		Guild->Interact(PC);
		Check(PS->HasAchievement(FName("TutorialGuild")), TEXT("guildmaster grants tutorial achievement"));
		Check(PS->GetItemCount(DCC::BronzeBox) == 1, TEXT("tutorial achievement gives 1 Bronze Box"));
		Check(PC->DoOpenBox(), TEXT("box opens inside safe room"));
		Check(PS->GetItemCount(DCC::BronzeBox) == 0, TEXT("box consumed"));
		Check(PS->HasAchievement(FName("BoxOpened")), TEXT("box achievement"));
		PS->AddItem(DCC::BronzeBox, 1);
		Teleport(Pawn, FVector(0, 0, 200));
		Next(1.5f); break;
	case 2:
		Check(!PS->bInSafeRoom, TEXT("leaving safe room clears flag"));
		Check(!PC->DoOpenBox(), TEXT("box refuses to open outside safe room"));
		Check(PS->GetItemCount(DCC::BronzeBox) == 1, TEXT("refused box not consumed"));
		Teleport(Pawn, Room->GetActorLocation());
		Next(5.f); break;
	case 3:
		{
			Check(Room->State == EDCCBossRoomState::Active, TEXT("boss room locks after the grace delay"));
			Check(Room->Boss != nullptr, TEXT("boss spawned"));
			TArray<AActor*> Doors;
			UGameplayStatics::GetAllActorsWithTag(W, Room->DoorTag, Doors);
			Check(Doors.Num() > 0, TEXT("door actors found by tag"));
			bool bAllSolid = Doors.Num() > 0;
			for (AActor* D : Doors) { bAllSolid &= D->GetActorEnableCollision() && !D->IsHidden(); }
			Check(bAllSolid, TEXT("doors are solid and visible while locked"));
			if (Room->Boss)
			{
				const float Before = Room->Boss->Stats->Health;
				UGameplayStatics::ApplyDamage(Room->Boss, 100.f, PC, Pawn, UDamageType::StaticClass());
				Check(Room->Boss->Stats->Health < Before, TEXT("boss takes damage"));
				UGameplayStatics::ApplyDamage(Room->Boss, 100000.f, PC, Pawn, UDamageType::StaticClass());
			}
			Next(1.5f);
		}
		break;
	case 4:
		{
			Check(Room->State == EDCCBossRoomState::Cleared, TEXT("room is cleared after boss death"));
			TArray<AActor*> Doors;
			UGameplayStatics::GetAllActorsWithTag(W, Room->DoorTag, Doors);
			bool bOpen = true;
			for (AActor* D : Doors) { bOpen &= !D->GetActorEnableCollision() && D->IsHidden(); }
			Check(bOpen, TEXT("doors unlocked after boss death"));
			Check(PS->HasAchievement(FName("NeighbourhoodBoss")), TEXT("boss achievement"));
			Check(PS->HasAchievement(FName("FirstBlood")), TEXT("first blood achievement"));
			Check(PS->BossStars == 1 && PS->MapsFound == 1, TEXT("star and map awarded"));
			Check(PS->GetItemCount(DCC::BronzeBox) == 2, TEXT("boss achievement grants a Bronze Box"));
			Check(PS->CrawlerLevel > 1, TEXT("xp from boss caused a level up"));
			ADCCLootBox* Box = nullptr;
			for (TActorIterator<ADCCLootBox> It(W); It; ++It) { Box = *It; }
			Check(Box != nullptr, TEXT("boss loot box spawned"));
			if (Box) { Box->Interact(PC); }
			Check(PS->GetItemCount(DCC::BronzeBox) == 3, TEXT("loot box pickup adds a box"));
			const ADCCGameState* GS = GetGameState<ADCCGameState>();
			Check(GS && GS->PlayClockRemaining < GS->PlayClockTotal, TEXT("play clock is counting down"));
			// Enemy test: spawn a goblin 600 cm away on open plaza ground and let it hunt the player.
			Teleport(Pawn, FVector(0, 0, 200));
			FActorSpawnParameters P; P.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn;
			TestEnemy = W->SpawnActor<ADCCEnemy>(ADCCEnemy::StaticClass(), FVector(600, 0, 120), FRotator::ZeroRotator, P);
			Check(TestEnemy != nullptr, TEXT("enemy spawns"));
			if (const UDCCStatsComponent* S0 = Pawn->FindComponentByClass<UDCCStatsComponent>()) { HealthBefore = S0->Health; }
			Next(5.f);
		}
		break;
	case 5:
		{
			const UDCCStatsComponent* S0 = Pawn->FindComponentByClass<UDCCStatsComponent>();
			Check(TestEnemy && FVector::Dist2D(TestEnemy->GetActorLocation(), Pawn->GetActorLocation()) < 300.f, TEXT("enemy chased the player"));
			Check(S0 && S0->Health < HealthBefore, TEXT("enemy damaged the player"));
			if (TestEnemy) { UGameplayStatics::ApplyDamage(TestEnemy, 100000.f, PC, Pawn, UDamageType::StaticClass()); }
			Check(TestEnemy && TestEnemy->Stats->bDead, TEXT("enemy dies when killed"));
			// Safe room: an enemy must not hurt a player who is inside one.
			PS->bInSafeRoom = true;
			ADCCEnemy* E2 = W->SpawnActor<ADCCEnemy>(ADCCEnemy::StaticClass(), FVector(300, 0, 120), FRotator::ZeroRotator);
			if (S0) { HealthBefore = S0->Health; }
			TestEnemy = E2;
			Next(3.f);
		}
		break;
	case 6:
		{
			const UDCCStatsComponent* S0 = Pawn->FindComponentByClass<UDCCStatsComponent>();
			Check(S0 && S0->Health >= HealthBefore, TEXT("enemy ignores a player in a safe room"));
			PS->bInSafeRoom = false;
			if (TestEnemy) { TestEnemy->Destroy(); }
			Next(0.5f);
		}
		break;
	case 7:
		{
			ADCCPuzzleDoor* Door = nullptr;
			for (TActorIterator<ADCCPuzzleDoor> It(W); It; ++It) { Door = *It; }
			if (!Door || Door->Solution.Num() < 2) { UE_LOG(LogDCC, Log, TEXT("[DCC-SELFTEST] (no puzzle door in this level, puzzle test skipped)")); Next(0.2f); break; }
			auto Press = [&](FName Name) -> bool
			{
				for (TActorIterator<ADCCPuzzleGlyph> It(W); It; ++It)
				{
					if (It->PuzzleId == Door->PuzzleId && It->GlyphName == Name) { It->Interact(PC); return true; }
				}
				return false;
			};
			bool bAllGlyphs = true;
			for (const FName& N : Door->Solution) { bool bFound = false; for (TActorIterator<ADCCPuzzleGlyph> It(W); It; ++It) { bFound |= (It->PuzzleId == Door->PuzzleId && It->GlyphName == N); } bAllGlyphs &= bFound; }
			Check(bAllGlyphs, TEXT("every glyph in the solution exists in the level"));
			Check(Door->GetActorEnableCollision() && !Door->bSolved, TEXT("puzzle door starts locked and solid"));
			Press(Door->Solution.Last());   // wrong first press
			Check(!Door->bSolved && Door->Progress == 0, TEXT("wrong glyph does not progress"));
			Press(Door->Solution[0]); Press(Door->Solution[1]);
			Check(Door->Progress == 2 && !Door->bSolved, TEXT("correct glyphs build progress"));
			Press(Door->Solution.Last() == Door->Solution[2 % Door->Solution.Num()] ? Door->Solution[0] : Door->Solution[0]);  // out-of-order press resets
			Check(Door->Progress <= 1, TEXT("out-of-order glyph resets progress"));
			for (const FName& N : Door->Solution) { Press(N); }
			Check(Door->bSolved, TEXT("correct full sequence solves the puzzle"));
			Check(!Door->GetActorEnableCollision(), TEXT("solved puzzle door stops blocking"));
			Check(PS->HasAchievement(FName("PuzzleSolved")), TEXT("puzzle achievement granted"));
			Next(0.2f);
		}
		break;
	default:
		UE_LOG(LogDCC, Log, TEXT("[DCC-SELFTEST] RESULT: %s (%d passed, %d failed)"), Failed == 0 && Passed > 0 ? TEXT("PASS") : TEXT("FAIL"), Passed, Failed);
		W->Exec(W, TEXT("quit"));
		break;
	}
}
