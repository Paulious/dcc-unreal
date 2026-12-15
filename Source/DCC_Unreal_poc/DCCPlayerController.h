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
	UFUNCTION(Server, Reliable) void ServerAttack();
	UFUNCTION(Server, Reliable) void ServerInteract();
	UFUNCTION(Server, Reliable) void ServerOpenBox();
	UFUNCTION(Server, Reliable) void ServerSetBlocking(bool bBlock);
	UFUNCTION(Server, Reliable) void ServerDodge();

	/** Block (held) or the short dodge window. Incoming damage is ignored. */
	bool IsProtecting() const;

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
	virtual void PlayerTick(float DeltaTime) override;

	UPROPERTY(EditAnywhere, Category = "DCC") float AttackCooldown = 0.6f;
	/** Nearest living enemy inside this distance is the punch target, from any direction. */
	UPROPERTY(EditAnywhere, Category = "DCC") float AttackLockRange = 320.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float DodgeCooldown = 0.8f;
	UPROPERTY(EditAnywhere, Category = "DCC") float DodgeInvulnSeconds = 0.4f;
	UPROPERTY(EditAnywhere, Category = "DCC") float DodgeSpeed = 1100.f;
	UPROPERTY(EditAnywhere, Category = "DCC") float RespawnSeconds = 4.f;

private:
	class ADCCEnemy* FindAttackTarget() const;
	void FaceTarget(AActor* Target);
	void ApplyBlocking(bool bBlock);
	/** Climb a chest-high ledge when Space is pressed. Ordinary steps stay a walk. */
	bool TryMantle();

	void OnAttackInput();
	void OnBlockPressed();
	void OnBlockReleased();
	void OnDodgeInput();
	void OnInteractInput() { ServerInteract(); }
	void OnOpenBoxInput() { ServerOpenBox(); }
	void Respawn();

	float LastAttackTime = -10.f;
	float LastDodgeTime = -10.f;
	float DodgeInvulnUntil = -10.f;
	float BaseWalkSpeed = -1.f;
	bool bBlocking = false;
	UPROPERTY() TObjectPtr<UInputMappingContext> DCCContext;
	UPROPERTY() TObjectPtr<UInputAction> AttackAction;
	UPROPERTY() TObjectPtr<UInputAction> BlockAction;
	UPROPERTY() TObjectPtr<UInputAction> DodgeAction;
	UPROPERTY() TObjectPtr<UInputAction> InteractAction;
	UPROPERTY() TObjectPtr<UInputAction> OpenBoxAction;
	FTimerHandle RespawnTimer;
};
