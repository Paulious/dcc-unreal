#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "DCCPlayerController.generated.h"

class UInputAction;
class UInputMappingContext;

UCLASS()
class ADCCPlayerController : public APlayerController
{
	GENERATED_BODY()
public:
	ADCCPlayerController();

	UFUNCTION(Client, Reliable) void ClientToast(const FString& Title, const FString& Body, FLinearColor Color, float Duration);
	UFUNCTION(Client, Unreliable) void ClientAttackFx(FVector Center, float Radius);
	UFUNCTION(Server, Reliable) void ServerAttack();
	UFUNCTION(Server, Reliable) void ServerInteract();
	UFUNCTION(Server, Reliable) void ServerOpenBox();

	// Server-side implementations (also called directly by the self test).
	void DoAttack();
	void DoInteract();
	bool DoOpenBox();

	/** Nearest usable interactable in range of the pawn, or null. Safe to call on client or server. */
	AActor* FindInteractable(float Range = 260.f) const;

	UFUNCTION() void OnPawnDied(AActor* Victim, AActor* Killer);

	virtual void BeginPlay() override;
	virtual void SetupInputComponent() override;
	virtual void OnPossess(APawn* InPawn) override;

	UPROPERTY(EditAnywhere, Category = "DCC") float AttackCooldown = 0.6f;
	UPROPERTY(EditAnywhere, Category = "DCC") float AttackRadius = 220.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float RespawnSeconds = 4.f;

private:
	void OnAttackInput() { ServerAttack(); }
	void OnInteractInput() { ServerInteract(); }
	void OnOpenBoxInput() { ServerOpenBox(); }
	void Respawn();

	float LastAttackTime = -10.f;
	UPROPERTY() TObjectPtr<UInputMappingContext> DCCContext;
	UPROPERTY() TObjectPtr<UInputAction> AttackAction;
	UPROPERTY() TObjectPtr<UInputAction> InteractAction;
	UPROPERTY() TObjectPtr<UInputAction> OpenBoxAction;
	FTimerHandle RespawnTimer;
};
