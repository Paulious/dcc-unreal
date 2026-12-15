#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "DCCHUD.generated.h"

struct FDCCToast
{
	FString Title;
	FString Body;
	FLinearColor Color;
	double Expires = 0.0;
};

/** Minimal canvas HUD: health, level/xp, timer, boxes, toasts, interact prompt and the boss bar. */
UCLASS()
class ADCCHUD : public AHUD
{
	GENERATED_BODY()
public:
	void AddToast(const FString& Title, const FString& Body, FLinearColor Color, float Duration);
	virtual void DrawHUD() override;

private:
	TArray<FDCCToast> Toasts;
	void Bar(float X, float Y, float W, float H, float Frac, FLinearColor Fill);
	float DrawWrapped(UFont* Font, const FString& Text, float X, float Y, float MaxW, float Scale, const FLinearColor& Color);
};
