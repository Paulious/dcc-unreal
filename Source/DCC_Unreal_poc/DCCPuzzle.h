#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "DCCInteractable.h"
#include "DCCPuzzle.generated.h"

class UStaticMeshComponent;
class UPointLightComponent;
class UBoxComponent;
class UTextRenderComponent;

/** A locked door that opens when its glyph sequence is entered correctly. Progress is shared by everyone (co-op). */
UCLASS()
class ADCCPuzzleDoor : public AActor
{
	GENERATED_BODY()
public:
	ADCCPuzzleDoor();

	/** Invisible-in-game collision box (resize with actor scale). */
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Mesh;
	/** Decorative door model shown in game; hides with the actor when solved. Collision is on Mesh. */
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Visual;

	/** Ties glyphs and plaque to this door. */
	UPROPERTY(EditAnywhere, Category = "DCC") FName PuzzleId = "Puzzle1";
	/** Glyph names in the order they must be touched. */
	UPROPERTY(EditAnywhere, Category = "DCC") TArray<FName> Solution;
	UPROPERTY(ReplicatedUsing = OnRep_Solved, BlueprintReadOnly) bool bSolved = false;
	UPROPERTY(Replicated, BlueprintReadOnly) int32 Progress = 0;
	/** Seconds the chain stays lit after a glyph wakes. Waking the next glyph refreshes it; if it runs out, everything goes dark. */
	UPROPERTY(EditAnywhere, Category = "DCC") float WindowSeconds = 14.f;
	/** Seconds left on the chain (replicated for the glyph glow). */
	UPROPERTY(Replicated, BlueprintReadOnly) float WindowLeft = 0.f;

	/** Server: a player touched a glyph. Returns true if the door is now solved. */
	bool Submit(FName Glyph, class ADCCPlayerController* PC);
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
	virtual void Tick(float DeltaSeconds) override;

protected:
	double Deadline = 0.0;
	virtual void BeginPlay() override;
	UFUNCTION() void OnRep_Solved();
	void ApplyState();
	void Announce(const FString& Title, const FString& Body, FLinearColor Color);
};

/** A glyph plate set into the floor. Stand on it until it wakes; then wake the next before the chain fades. */
UCLASS()
class ADCCPuzzleGlyph : public AActor, public IDCCInteractable
{
	GENERATED_BODY()
public:
	ADCCPuzzleGlyph();
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UBoxComponent> Trigger;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UTextRenderComponent> Label;
	UPROPERTY(VisibleAnywhere) TObjectPtr<UPointLightComponent> Glow;
	UPROPERTY(EditAnywhere, Category = "DCC") FName PuzzleId = "Puzzle1";
	UPROPERTY(EditAnywhere, Category = "DCC") FName GlyphName = "Sun";
	/** How long a player must stand on the plate for it to wake. */
	UPROPERTY(EditAnywhere, Category = "DCC") float HoldSeconds = 2.5f;
	UPROPERTY(Replicated) float HoldFraction = 0.f;

	virtual FString GetInteractPrompt(const ADCCPlayerController* PC) const override { return FString(); }
	/** Instant activation (debug / self-test). Normal play uses standing on the plate. */
	virtual void Interact(ADCCPlayerController* PC) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

protected:
	virtual void BeginPlay() override;
	UPROPERTY() TObjectPtr<ADCCPuzzleDoor> Door;
	float PlateBase = 0.f;
};

/** A readable plaque: shows its text to the player who uses it. */
UCLASS()
class ADCCPlaque : public AActor, public IDCCInteractable
{
	GENERATED_BODY()
public:
	ADCCPlaque();
	UPROPERTY(VisibleAnywhere) TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY(EditAnywhere, Category = "DCC") FString Title = TEXT("Weathered plaque");
	UPROPERTY(EditAnywhere, Category = "DCC", meta = (MultiLine = true)) FString Text;

	virtual FString GetInteractPrompt(const ADCCPlayerController* PC) const override { return FString::Printf(TEXT("[E] Read: %s"), *Title); }
	virtual void Interact(ADCCPlayerController* PC) override;
};
