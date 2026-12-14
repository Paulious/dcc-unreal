#include "DCCPlayerController.h"
#include "DCCHUD.h"
#include "DCCInteractable.h"
#include "DCCPlayerState.h"
#include "DCCStatsComponent.h"
#include "DCCEnemy.h"
#include "DCCTypes.h"
#include "DCC_Unreal_poc.h"
#include "DrawDebugHelpers.h"
#include "Engine/LocalPlayer.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EngineUtils.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Pawn.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "Kismet/GameplayStatics.h"

ADCCPlayerController::ADCCPlayerController() {}

void ADCCPlayerController::BeginPlay()
{
	Super::BeginPlay();
	if (IsLocalController())
	{
		if (UEnhancedInputLocalPlayerSubsystem* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(GetLocalPlayer()))
		{
			// Keep the template's movement/look/jump bindings (the character blueprint reads these actions).
			if (UInputMappingContext* Def = LoadObject<UInputMappingContext>(nullptr, TEXT("/Game/Input/IMC_Default.IMC_Default"))) { Sub->AddMappingContext(Def, 0); }
			if (UInputMappingContext* Mouse = LoadObject<UInputMappingContext>(nullptr, TEXT("/Game/Input/IMC_MouseLook.IMC_MouseLook"))) { Sub->AddMappingContext(Mouse, 0); }
			if (DCCContext) { Sub->AddMappingContext(DCCContext, 1); }
		}
	}
}

void ADCCPlayerController::SetupInputComponent()
{
	Super::SetupInputComponent();
	AttackAction = NewObject<UInputAction>(this, TEXT("IA_DCC_Attack"));
	InteractAction = NewObject<UInputAction>(this, TEXT("IA_DCC_Interact"));
	OpenBoxAction = NewObject<UInputAction>(this, TEXT("IA_DCC_OpenBox"));
	for (UInputAction* A : { AttackAction.Get(), InteractAction.Get(), OpenBoxAction.Get() }) { A->ValueType = EInputActionValueType::Boolean; }

	DCCContext = NewObject<UInputMappingContext>(this, TEXT("IMC_DCC"));
	DCCContext->MapKey(AttackAction, EKeys::LeftMouseButton);
	DCCContext->MapKey(AttackAction, EKeys::F);
	DCCContext->MapKey(InteractAction, EKeys::E);
	DCCContext->MapKey(OpenBoxAction, EKeys::B);

	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(InputComponent))
	{
		EIC->BindAction(AttackAction, ETriggerEvent::Started, this, &ADCCPlayerController::OnAttackInput);
		EIC->BindAction(InteractAction, ETriggerEvent::Started, this, &ADCCPlayerController::OnInteractInput);
		EIC->BindAction(OpenBoxAction, ETriggerEvent::Started, this, &ADCCPlayerController::OnOpenBoxInput);
	}
}

void ADCCPlayerController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	if (!InPawn || !HasAuthority()) { return; }
	UDCCStatsComponent* S = InPawn->FindComponentByClass<UDCCStatsComponent>();
	if (!S)
	{
		S = NewObject<UDCCStatsComponent>(InPawn, TEXT("DCCStats"));
		S->SetIsReplicated(true);
		S->RegisterComponent();
	}
	if (const ADCCPlayerState* PS = GetPlayerState<ADCCPlayerState>()) { S->SetMaxHealth(PS->GetMaxHealthForLevel(), true); }
	S->OnDeath.AddUniqueDynamic(this, &ADCCPlayerController::OnPawnDied);
	S->Attackers.Reset();
}

void ADCCPlayerController::ClientToast_Implementation(const FString& Title, const FString& Body, FLinearColor Color, float Duration)
{
	if (ADCCHUD* H = Cast<ADCCHUD>(GetHUD())) { H->AddToast(Title, Body, Color, Duration); }
	UE_LOG(LogDCC, Log, TEXT("[Toast] %s | %s"), *Title, *Body);
}

void ADCCPlayerController::ClientAttackFx_Implementation(FVector Center, float Radius)
{
#if !UE_BUILD_SHIPPING
	DrawDebugSphere(GetWorld(), Center, Radius, 12, FColor::Yellow, false, 0.15f, 0, 2.f);
#endif
}

void ADCCPlayerController::ServerAttack_Implementation() { DoAttack(); }
void ADCCPlayerController::ServerInteract_Implementation() { DoInteract(); }
void ADCCPlayerController::ServerOpenBox_Implementation() { DoOpenBox(); }

void ADCCPlayerController::DoAttack()
{
	APawn* P = GetPawn();
	ADCCPlayerState* PS = GetPlayerState<ADCCPlayerState>();
	if (!P || !PS || !GetWorld()) { return; }
	const UDCCStatsComponent* Mine = P->FindComponentByClass<UDCCStatsComponent>();
	if (Mine && Mine->bDead) { return; }
	const float Now = GetWorld()->GetTimeSeconds();
	if (Now - LastAttackTime < AttackCooldown) { return; }
	LastAttackTime = Now;

	const FVector Center = P->GetActorLocation() + P->GetActorForwardVector() * 130.f;
	ClientAttackFx(Center, AttackRadius);
	for (TActorIterator<ADCCEnemy> It(GetWorld()); It; ++It)
	{
		ADCCEnemy* E = *It;
		const UDCCStatsComponent* S = E->Stats;
		if (!S || S->bDead) { continue; }
		// distance to the capsule surface so big bosses can be hit
		const float Reach = AttackRadius + E->GetSimpleCollisionRadius();
		if (FVector::Dist(Center, E->GetActorLocation()) <= Reach)
		{
			UGameplayStatics::ApplyDamage(E, PS->GetAttackDamage(), this, P, UDamageType::StaticClass());
		}
	}
}

AActor* ADCCPlayerController::FindInteractable(float Range) const
{
	const APawn* P = GetPawn();
	if (!P || !GetWorld()) { return nullptr; }
	AActor* Best = nullptr;
	float BestDist = Range;
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor* A = *It;
		const IDCCInteractable* I = Cast<IDCCInteractable>(A);
		if (!I || !I->CanInteract(this)) { continue; }
		const float D = FVector::Dist(A->GetActorLocation(), P->GetActorLocation());
		if (D < BestDist) { BestDist = D; Best = A; }
	}
	return Best;
}

void ADCCPlayerController::DoInteract()
{
	if (AActor* A = FindInteractable())
	{
		if (IDCCInteractable* I = Cast<IDCCInteractable>(A)) { I->Interact(this); }
	}
}

bool ADCCPlayerController::DoOpenBox()
{
	ADCCPlayerState* PS = GetPlayerState<ADCCPlayerState>();
	if (!PS || !HasAuthority()) { return false; }
	if (PS->GetItemCount(DCC::BronzeBox) <= 0)
	{
		PS->Toast(TEXT("No boxes"), TEXT("You have no unopened boxes."), FLinearColor(0.8f, 0.8f, 0.8f), 3.f);
		return false;
	}
	if (!PS->bInSafeRoom)
	{
		PS->Toast(TEXT("Not here"), TEXT("Boxes can only be opened inside a safe room."), FLinearColor(1.f, 0.5f, 0.3f), 4.f);
		return false;
	}
	PS->ConsumeItem(DCC::BronzeBox, 1);
	const int32 Roll = FMath::RandRange(0, 99);
	FString What;
	if (Roll < 25) { PS->AddItem(DCC::Torch, 1); What = TEXT("A Torch. Another one."); }
	else if (Roll < 55) { PS->AddItem(DCC::HealthPotion, 1); What = TEXT("A Health Potion."); }
	else if (Roll < 85) { const int32 G = FMath::RandRange(20, 60); PS->AddItem(DCC::Gold, G); What = FString::Printf(TEXT("%d Gold Coins."), G); }
	else
	{
		PS->AddItem(DCC::RingCon, 1);
		What = TEXT("A Ring of Constitution +1!");
		if (APawn* P = GetPawn())
		{
			if (UDCCStatsComponent* S = P->FindComponentByClass<UDCCStatsComponent>()) { S->SetMaxHealth(S->MaxHealth + 10.f, false); }
		}
	}
	PS->Toast(TEXT("Bronze Box opened"), What, FLinearColor(1.f, 0.75f, 0.35f), 6.f);
	PS->AwardAchievement(FName("BoxOpened"));
	return true;
}

void ADCCPlayerController::OnPawnDied(AActor* Victim, AActor* Killer)
{
	if (!HasAuthority()) { return; }
	if (ADCCPlayerState* PS = GetPlayerState<ADCCPlayerState>())
	{
		PS->Toast(TEXT("You died"), FString::Printf(TEXT("Respawning in %d seconds."), FMath::RoundToInt(RespawnSeconds)), FLinearColor::Red, RespawnSeconds);
	}
	if (APawn* P = GetPawn())
	{
		P->DisableInput(this);
		P->SetLifeSpan(RespawnSeconds + 0.5f);
	}
	GetWorldTimerManager().SetTimer(RespawnTimer, this, &ADCCPlayerController::Respawn, RespawnSeconds, false);
}

void ADCCPlayerController::Respawn()
{
	if (AGameModeBase* GM = GetWorld()->GetAuthGameMode())
	{
		if (APawn* Old = GetPawn()) { UnPossess(); Old->Destroy(); }
		if (ADCCPlayerState* PS = GetPlayerState<ADCCPlayerState>()) { PS->bInSafeRoom = false; }
		GM->RestartPlayer(this);
	}
}
