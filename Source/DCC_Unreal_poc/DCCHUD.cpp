#include "DCCHUD.h"
#include "DCCBoss.h"
#include "DCCEnemy.h"
#include "DCCGameState.h"
#include "DCCInteractable.h"
#include "DCCPlayerController.h"
#include "DCCPlayerState.h"
#include "DCCStatsComponent.h"
#include "DCCTypes.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"

void ADCCHUD::AddToast(const FString& Title, const FString& Body, FLinearColor Color, float Duration)
{
	FDCCToast T;
	T.Title = Title; T.Body = Body; T.Color = Color;
	T.Expires = (GetWorld() ? GetWorld()->GetTimeSeconds() : 0.0) + Duration;
	Toasts.Add(T);
	if (Toasts.Num() > 8) { Toasts.RemoveAt(0); }
}

void ADCCHUD::Bar(float X, float Y, float W, float H, float Frac, FLinearColor Fill)
{
	DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.72f), X - 3, Y - 3, W + 6, H + 6);
	DrawRect(Fill, X, Y, W * FMath::Clamp(Frac, 0.f, 1.f), H);
}

float ADCCHUD::DrawWrapped(UFont* Font, const FString& Text, float X, float Y, float MaxW, float Scale, const FLinearColor& Color)
{
	TArray<FString> Words;
	Text.ParseIntoArray(Words, TEXT(" "), true);
	if (Words.Num() == 0) { return Y; }
	FString Line;
	auto Flush = [&]()
	{
		if (Line.IsEmpty()) { return; }
		float TW = 0.f, TH = 0.f;
		GetTextSize(Line, TW, TH, Font, Scale);
		DrawText(Line, Color, X, Y, Font, Scale);
		Y += TH + 8.f;
		Line.Reset();
	};
	for (const FString& Word : Words)
	{
		const FString Trial = Line.IsEmpty() ? Word : Line + TEXT(" ") + Word;
		float TW = 0.f, TH = 0.f;
		GetTextSize(Trial, TW, TH, Font, Scale);
		if (TW > MaxW && !Line.IsEmpty())
		{
			Flush();
			Line = Word;
		}
		else
		{
			Line = Trial;
		}
	}
	Flush();
	return Y;
}

void ADCCHUD::DrawHUD()
{
	Super::DrawHUD();
	if (!Canvas || !GetWorld()) { return; }
	UFont* Font = GEngine->GetLargeFont();
	if (!Font) { Font = GEngine->GetMediumFont(); }
	UFont* Small = GEngine->GetMediumFont();
	const double Now = GetWorld()->GetTimeSeconds();
	ADCCPlayerController* PC = Cast<ADCCPlayerController>(GetOwningPlayerController());
	ADCCPlayerState* PS = PC ? PC->GetPlayerState<ADCCPlayerState>() : nullptr;
	const float W = Canvas->ClipX, H = Canvas->ClipY;

	// Collapse timer
	if (const ADCCGameState* GS = GetWorld()->GetGameState<ADCCGameState>())
	{
		const FString Collapse = GS->GetCollapseText();
		float TW = 0.f, TH = 0.f;
		GetTextSize(Collapse, TW, TH, Font, 1.05f);
		DrawText(Collapse, FLinearColor(1.f, 0.85f, 0.4f), (W - TW) * 0.5f, 18.f, Font, 1.05f);
	}

	// Player panel
	if (PS)
	{
		float Frac = 1.f;
		FString HP = TEXT("-");
		if (const APawn* P = PC->GetPawn())
		{
			if (const UDCCStatsComponent* S = P->FindComponentByClass<UDCCStatsComponent>())
			{
				Frac = S->GetHealthFraction();
				HP = FString::Printf(TEXT("%d / %d"), FMath::CeilToInt(S->Health), FMath::RoundToInt(S->MaxHealth));
			}
		}
		const FString Status = FString::Printf(TEXT("Crawler #%d    Level %d    Stars %d    Maps %d    Bronze Boxes %d"),
			PS->CrawlerNumber, PS->CrawlerLevel, PS->BossStars, PS->MapsFound, PS->GetItemCount(DCC::BronzeBox));
		float StatusScale = 1.05f;
		float SW = 0.f, SH = 0.f;
		GetTextSize(Status, SW, SH, Font, StatusScale);
		while (SW > W - 70.f && StatusScale > 0.65f)
		{
			StatusScale -= 0.05f;
			GetTextSize(Status, SW, SH, Font, StatusScale);
		}
		DrawText(Status, FLinearColor::White, 36.f, H - 168.f, Font, StatusScale);
		if (PS->bInSafeRoom) { DrawText(TEXT("SAFE ROOM"), FLinearColor(0.45f, 0.85f, 1.f), 36.f, H - 210.f, Font, 1.15f); }
		Bar(36.f, H - 112.f, 460.f, 32.f, Frac, FLinearColor(0.8f, 0.15f, 0.15f));
		DrawText(HP, FLinearColor::White, 48.f, H - 108.f, Font, 1.0f);
		Bar(36.f, H - 64.f, 460.f, 16.f, (float)PS->XP / FMath::Max(1, PS->XPForNextLevel()), FLinearColor(0.3f, 0.6f, 1.f));
	}

	// Boss bar
	for (TActorIterator<ADCCBoss> It(GetWorld()); It; ++It)
	{
		const ADCCBoss* B = *It;
		if (!B->Stats || B->Stats->bDead) { continue; }
		const FVector2D Where(W * 0.5f - 250.f, 50.f);
		Bar(Where.X, Where.Y + 24.f, 500.f, 16.f, B->Stats->GetHealthFraction(), B->bEnraged ? FLinearColor(1.f, 0.4f, 0.1f) : FLinearColor(0.7f, 0.1f, 0.1f));
		DrawText(B->DisplayName, FLinearColor::White, Where.X, Where.Y, Font, 1.0f);
		break;
	}

	// Enemy nameplates (not the boss, which has its own bar): name + health bar above the head
	if (PC && PC->PlayerCameraManager)
	{
		const FVector CamLoc = PC->PlayerCameraManager->GetCameraLocation();
		for (TActorIterator<ADCCEnemy> It(GetWorld()); It; ++It)
		{
			const ADCCEnemy* E = *It;
			if (!E->Stats || E->Stats->bDead || E->IsA(ADCCBoss::StaticClass())) { continue; }
			const FVector Head = E->GetActorLocation() + FVector(0.f, 0.f, E->GetSimpleCollisionHalfHeight() + 30.f);
			const float Dist = FVector::Dist(CamLoc, Head);
			if (Dist > 1800.f) { continue; }
			FHitResult Hit;
			FCollisionQueryParams QP(SCENE_QUERY_STAT(DCCNameplate), false, E);
			QP.AddIgnoredActor(PC->GetPawn());
			if (GetWorld()->LineTraceSingleByChannel(Hit, CamLoc, Head, ECC_Visibility, QP)) { continue; }
			const FVector S = Project(Head);
			if (S.Z <= 0.f) { continue; }
			const float Fade = FMath::Clamp((1800.f - Dist) / 600.f, 0.f, 1.f);
			const FLinearColor Tint = E->BodyColor;
			const float BarW = 140.f;
			const float NameScale = 1.05f;
			float TW = 0.f, TH = 0.f;
			GetTextSize(E->DisplayName, TW, TH, Small ? Small : Font, NameScale);
			DrawText(E->DisplayName, FLinearColor(FMath::Lerp(1.f, Tint.R, 0.5f), FMath::Lerp(1.f, Tint.G, 0.5f), FMath::Lerp(1.f, Tint.B, 0.5f), Fade), S.X - TW * 0.5f, S.Y - 36.f, Small ? Small : Font, NameScale);
			Bar(S.X - BarW * 0.5f, S.Y - 8.f, BarW, 10.f, E->Stats->GetHealthFraction(), FLinearColor(0.8f, 0.12f, 0.12f, Fade));
		}
	}

	// Interact prompt
	if (PC)
	{
		if (AActor* T = PC->FindInteractable())
		{
			if (const IDCCInteractable* I = Cast<IDCCInteractable>(T))
			{
				const FString Prompt = I->GetInteractPrompt(PC);
				float TW = 0.f, TH = 0.f;
				GetTextSize(Prompt, TW, TH, Font, 1.15f);
				const float PX = FMath::Max(24.f, (W - TW) * 0.5f);
				DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.62f), PX - 18.f, H * 0.62f - 10.f, TW + 36.f, TH + 22.f);
				DrawText(Prompt, FLinearColor::White, PX, H * 0.62f, Font, 1.15f);
			}
		}
	}

	// Toasts. Wide left-side plates so a 1600-wide window can hold a full sentence.
	Toasts.RemoveAll([Now](const FDCCToast& T) { return T.Expires < Now; });
	float Y = 78.f;
	const float BoxW = FMath::Clamp(W - 80.f, 520.f, 1100.f);
	const float BoxX = 28.f;
	const float TextW = BoxW - 48.f;
	for (const FDCCToast& T : Toasts)
	{
		float TitleW = 0.f, TitleH = 0.f;
		float TitleScale = 1.15f;
		GetTextSize(T.Title, TitleW, TitleH, Font, TitleScale);
		while (TitleW > TextW && TitleScale > 0.75f)
		{
			TitleScale -= 0.05f;
			GetTextSize(T.Title, TitleW, TitleH, Font, TitleScale);
		}
		float BodyH = 0.f;
		{
			TArray<FString> Words;
			T.Body.ParseIntoArray(Words, TEXT(" "), true);
			FString Line;
			for (const FString& Word : Words)
			{
				const FString Trial = Line.IsEmpty() ? Word : Line + TEXT(" ") + Word;
				float TW = 0.f, TH = 0.f;
				GetTextSize(Trial, TW, TH, Font, 1.0f);
				if (TW > TextW && !Line.IsEmpty())
				{
					BodyH += TH + 8.f;
					Line = Word;
				}
				else { Line = Trial; }
			}
			if (!Line.IsEmpty())
			{
				float TW = 0.f, TH = 0.f;
				GetTextSize(Line, TW, TH, Font, 1.0f);
				BodyH += TH;
			}
		}
		const float BoxH = 22.f + TitleH + 10.f + BodyH + 16.f;
		if (Y + BoxH > H - 230.f) { break; }
		DrawRect(FLinearColor(0.02f, 0.015f, 0.01f, 0.82f), BoxX, Y, BoxW, BoxH);
		DrawRect(T.Color, BoxX, Y, 8.f, BoxH);
		DrawText(T.Title, T.Color, BoxX + 24.f, Y + 12.f, Font, TitleScale);
		DrawWrapped(Font, T.Body, BoxX + 24.f, Y + 18.f + TitleH, TextW, 1.0f, FLinearColor(0.95f, 0.93f, 0.88f));
		Y += BoxH + 14.f;
	}
}
