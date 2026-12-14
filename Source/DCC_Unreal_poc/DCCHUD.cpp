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
	DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.6f), X - 2, Y - 2, W + 4, H + 4);
	DrawRect(Fill, X, Y, W * FMath::Clamp(Frac, 0.f, 1.f), H);
}

void ADCCHUD::DrawHUD()
{
	Super::DrawHUD();
	if (!Canvas || !GetWorld()) { return; }
	UFont* Font = GEngine->GetMediumFont();
	const double Now = GetWorld()->GetTimeSeconds();
	ADCCPlayerController* PC = Cast<ADCCPlayerController>(GetOwningPlayerController());
	ADCCPlayerState* PS = PC ? PC->GetPlayerState<ADCCPlayerState>() : nullptr;
	const float W = Canvas->ClipX, H = Canvas->ClipY;

	// Collapse timer
	if (const ADCCGameState* GS = GetWorld()->GetGameState<ADCCGameState>())
	{
		DrawText(GS->GetCollapseText(), FLinearColor(1.f, 0.8f, 0.3f), W * 0.5f - 170.f, 12.f, Font, 1.0f);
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
		Bar(30.f, H - 70.f, 300.f, 22.f, Frac, FLinearColor(0.8f, 0.15f, 0.15f));
		DrawText(HP, FLinearColor::White, 36.f, H - 68.f, Font, 0.9f);
		Bar(30.f, H - 40.f, 300.f, 10.f, (float)PS->XP / FMath::Max(1, PS->XPForNextLevel()), FLinearColor(0.3f, 0.6f, 1.f));
		DrawText(FString::Printf(TEXT("Crawler #%d   Level %d   Stars %d   Maps %d   Bronze Boxes %d"),
			PS->CrawlerNumber, PS->CrawlerLevel, PS->BossStars, PS->MapsFound, PS->GetItemCount(DCC::BronzeBox)),
			FLinearColor::White, 30.f, H - 100.f, Font, 0.85f);
		if (PS->bInSafeRoom) { DrawText(TEXT("SAFE ROOM"), FLinearColor(0.4f, 0.8f, 1.f), 30.f, H - 130.f, Font, 1.0f); }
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
			const float BarW = 90.f;
			float TW = 0.f, TH = 0.f;
			GetTextSize(E->DisplayName, TW, TH, Font, 0.8f);
			DrawText(E->DisplayName, FLinearColor(FMath::Lerp(1.f, Tint.R, 0.5f), FMath::Lerp(1.f, Tint.G, 0.5f), FMath::Lerp(1.f, Tint.B, 0.5f), Fade), S.X - TW * 0.5f, S.Y - 26.f, Font, 0.8f);
			Bar(S.X - BarW * 0.5f, S.Y - 8.f, BarW, 7.f, E->Stats->GetHealthFraction(), FLinearColor(0.8f, 0.12f, 0.12f, Fade));
		}
	}

	// Interact prompt
	if (PC)
	{
		if (AActor* T = PC->FindInteractable())
		{
			if (const IDCCInteractable* I = Cast<IDCCInteractable>(T))
			{
				DrawText(I->GetInteractPrompt(PC), FLinearColor::White, W * 0.5f - 120.f, H * 0.62f, Font, 1.0f);
			}
		}
	}

	// Toasts
	Toasts.RemoveAll([Now](const FDCCToast& T) { return T.Expires < Now; });
	float Y = 100.f;
	for (const FDCCToast& T : Toasts)
	{
		DrawRect(FLinearColor(0.f, 0.f, 0.f, 0.55f), W - 640.f, Y - 4.f, 620.f, 56.f);
		DrawText(T.Title, T.Color, W - 630.f, Y, Font, 1.0f);
		DrawText(T.Body, FLinearColor(0.9f, 0.9f, 0.9f), W - 630.f, Y + 24.f, Font, 0.8f);
		Y += 64.f;
	}
}
