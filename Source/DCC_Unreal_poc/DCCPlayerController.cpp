#include "DCCPlayerController.h"
#include "DCCHUD.h"
#include "DCCClutterKick.h"
#include "DCCInteractable.h"
#include "DCCPlayerState.h"
#include "DCCStatsComponent.h"
#include "DCCEnemy.h"
#include "DCCTypes.h"
#include "DCC_Unreal_poc.h"
#include "Engine/LocalPlayer.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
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
	BlockAction = NewObject<UInputAction>(this, TEXT("IA_DCC_Block"));
	DodgeAction = NewObject<UInputAction>(this, TEXT("IA_DCC_Dodge"));
	BlockAction->ValueType = EInputActionValueType::Boolean;
	DodgeAction->ValueType = EInputActionValueType::Boolean;

	DCCContext->MapKey(AttackAction, EKeys::LeftMouseButton);
	DCCContext->MapKey(AttackAction, EKeys::F);
	DCCContext->MapKey(BlockAction, EKeys::RightMouseButton);
	DCCContext->MapKey(DodgeAction, EKeys::LeftShift);
	DCCContext->MapKey(InteractAction, EKeys::E);
	DCCContext->MapKey(OpenBoxAction, EKeys::B);

	if (UEnhancedInputComponent* EIC = Cast<UEnhancedInputComponent>(InputComponent))
	{
		EIC->BindAction(AttackAction, ETriggerEvent::Started, this, &ADCCPlayerController::OnAttackInput);
		EIC->BindAction(BlockAction, ETriggerEvent::Started, this, &ADCCPlayerController::OnBlockPressed);
		EIC->BindAction(BlockAction, ETriggerEvent::Completed, this, &ADCCPlayerController::OnBlockReleased);
		EIC->BindAction(BlockAction, ETriggerEvent::Canceled, this, &ADCCPlayerController::OnBlockReleased);
		EIC->BindAction(DodgeAction, ETriggerEvent::Started, this, &ADCCPlayerController::OnDodgeInput);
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
	if (!InPawn->FindComponentByClass<UDCCClutterKick>())
	{
		UDCCClutterKick* Kick = NewObject<UDCCClutterKick>(InPawn, TEXT("DCCClutterKick"));
		Kick->RegisterComponent();
	}
}

void ADCCPlayerController::ClientToast_Implementation(const FString& Title, const FString& Body, FLinearColor Color, float Duration)
{
	if (ADCCHUD* H = Cast<ADCCHUD>(GetHUD())) { H->AddToast(Title, Body, Color, Duration); }
	UE_LOG(LogDCC, Log, TEXT("[Toast] %s | %s"), *Title, *Body);
}

void ADCCPlayerController::ServerAttack_Implementation() { DoAttack(); }
void ADCCPlayerController::ServerInteract_Implementation() { DoInteract(); }
void ADCCPlayerController::ServerOpenBox_Implementation() { DoOpenBox(); }
void ADCCPlayerController::ServerSetBlocking_Implementation(bool bBlock) { ApplyBlocking(bBlock); }

void ADCCPlayerController::ServerDodge_Implementation()
{
	APawn* P = GetPawn();
	if (!P || !GetWorld() || GetWorld()->IsPaused()) { return; }
	const UDCCStatsComponent* Mine = P->FindComponentByClass<UDCCStatsComponent>();
	if (Mine && Mine->bDead) { return; }
	const float Now = GetWorld()->GetTimeSeconds();
	if (Now - LastDodgeTime < DodgeCooldown) { return; }
	ACharacter* C = Cast<ACharacter>(P);
	if (!C) { return; }

	ApplyBlocking(false);
	FVector Dir = C->GetLastMovementInputVector().GetSafeNormal2D();
	if (Dir.IsNearlyZero())
	{
		if (const AActor* Threat = FindAttackTarget())
		{
			Dir = (C->GetActorLocation() - Threat->GetActorLocation()).GetSafeNormal2D();
		}
		if (Dir.IsNearlyZero()) { Dir = -C->GetActorForwardVector().GetSafeNormal2D(); }
	}
	LastDodgeTime = Now;
	DodgeInvulnUntil = Now + DodgeInvulnSeconds;
	C->LaunchCharacter(Dir * DodgeSpeed + FVector(0.f, 0.f, 160.f), true, true);
}

bool ADCCPlayerController::IsProtecting() const
{
	if (bBlocking) { return true; }
	const UWorld* W = GetWorld();
	return W && W->GetTimeSeconds() < DodgeInvulnUntil;
}

void ADCCPlayerController::OnAttackInput()
{
	if (AActor* Target = FindAttackTarget()) { FaceTarget(Target); }
	ServerAttack();
}

void ADCCPlayerController::OnBlockPressed()
{
	ApplyBlocking(true);
	ServerSetBlocking(true);
}

void ADCCPlayerController::OnBlockReleased()
{
	ApplyBlocking(false);
	ServerSetBlocking(false);
}

void ADCCPlayerController::OnDodgeInput() { ServerDodge(); }

void ADCCPlayerController::PlayerTick(float DeltaTime)
{
	Super::PlayerTick(DeltaTime);
	if (!IsLocalController() || !HasAuthority() || !GetWorld() || GetWorld()->IsPaused()) { return; }
	if (!WasInputKeyJustPressed(EKeys::SpaceBar)) { return; }
	ACharacter* C = Cast<ACharacter>(GetPawn());
	if (!C) { return; }
	if (TryMantle())
	{
		C->StopJumping();
		if (UCharacterMovementComponent* Move = C->GetCharacterMovement())
		{
			Move->Velocity.Z = 0.f;
			Move->SetMovementMode(MOVE_Walking);
		}
	}
}

bool ADCCPlayerController::TryMantle()
{
	ACharacter* C = Cast<ACharacter>(GetPawn());
	if (!C || !GetWorld()) { return false; }
	UCharacterMovementComponent* Move = C->GetCharacterMovement();
	if (!Move) { return false; }
	const UDCCStatsComponent* Mine = C->FindComponentByClass<UDCCStatsComponent>();
	if (Mine && Mine->bDead) { return false; }
	// A hard fall is not a climb. A standing press or the start of a jump is.
	if (Move->IsFalling() && Move->Velocity.Z < -180.f) { return false; }

	const float HalfH = C->GetSimpleCollisionHalfHeight();
	const float Radius = C->GetSimpleCollisionRadius();
	const FVector Loc = C->GetActorLocation();
	const float FeetZ = Loc.Z - HalfH;
	const FVector Forward = GetControlRotation().Vector().GetSafeNormal2D();
	if (Forward.IsNearlyZero()) { return false; }

	// 55 cm is above a normal step. 220 cm is a broken wall, not a storey.
	constexpr float MinRise = 55.f;
	constexpr float MaxRise = 220.f;

	FCollisionQueryParams QP(SCENE_QUERY_STAT(DCCMantle), false, C);
	const FVector Chest(Loc.X, Loc.Y, FeetZ + 80.f);
	FHitResult Wall;
	if (!GetWorld()->LineTraceSingleByChannel(Wall, Chest, Chest + Forward * (Radius + 80.f), ECC_WorldStatic, QP)) { return false; }
	if (Wall.bStartPenetrating || Wall.ImpactNormal.Z > 0.45f) { return false; }

	const FVector High(Loc.X, Loc.Y, FeetZ + MaxRise + 30.f);
	FHitResult HighHit;
	if (GetWorld()->LineTraceSingleByChannel(HighHit, High, High + Forward * (Radius + 110.f), ECC_WorldStatic, QP)
		&& HighHit.Distance < Radius + 50.f)
	{
		return false;
	}

	const FVector DownStart = Wall.ImpactPoint + Forward * (Radius + 36.f) + FVector(0.f, 0.f, MaxRise + 40.f);
	FHitResult Floor;
	if (!GetWorld()->LineTraceSingleByChannel(Floor, DownStart, DownStart - FVector(0.f, 0.f, MaxRise + 80.f), ECC_WorldStatic, QP)) { return false; }
	if (Floor.ImpactNormal.Z < 0.65f) { return false; }
	const float Rise = Floor.ImpactPoint.Z - FeetZ;
	if (Rise < MinRise || Rise > MaxRise) { return false; }

	const FVector Dest(Floor.ImpactPoint.X, Floor.ImpactPoint.Y, Floor.ImpactPoint.Z + HalfH + 4.f);
	const FVector Tries[] = { Dest, Dest + Forward * 35.f, Dest + Forward * 70.f };
	for (const FVector& Try : Tries)
	{
		FHitResult Sweep;
		if (C->SetActorLocation(Try, true, &Sweep, ETeleportType::TeleportPhysics))
		{
			Move->Velocity.Z = 0.f;
			Move->SetMovementMode(MOVE_Walking);
			return true;
		}
	}
	return false;
}

void ADCCPlayerController::ApplyBlocking(bool bBlock)
{
	bBlocking = bBlock;
	ACharacter* C = Cast<ACharacter>(GetPawn());
	if (!C || !C->GetCharacterMovement()) { return; }
	UCharacterMovementComponent* Move = C->GetCharacterMovement();
	if (BaseWalkSpeed <= 0.f) { BaseWalkSpeed = Move->MaxWalkSpeed; }
	Move->MaxWalkSpeed = bBlock ? BaseWalkSpeed * 0.35f : BaseWalkSpeed;
}

void ADCCPlayerController::FaceTarget(AActor* Target)
{
	APawn* P = GetPawn();
	if (!P || !Target) { return; }
	FVector To = Target->GetActorLocation() - P->GetActorLocation();
	To.Z = 0.f;
	if (To.IsNearlyZero()) { return; }
	const float Yaw = To.Rotation().Yaw;
	P->SetActorRotation(FRotator(0.f, Yaw, 0.f));
	SetControlRotation(FRotator(GetControlRotation().Pitch, Yaw, 0.f));
}

ADCCEnemy* ADCCPlayerController::FindAttackTarget() const
{
	const APawn* P = GetPawn();
	if (!P || !GetWorld()) { return nullptr; }
	ADCCEnemy* Best = nullptr;
	float BestDist = AttackLockRange;
	for (TActorIterator<ADCCEnemy> It(GetWorld()); It; ++It)
	{
		ADCCEnemy* E = *It;
		const UDCCStatsComponent* S = E->Stats;
		if (!S || S->bDead) { continue; }
		const FVector From = P->GetActorLocation();
		const FVector To = E->GetActorLocation();
		const float Dist = FVector::Dist(From, To) - E->GetSimpleCollisionRadius();
		if (Dist >= BestDist) { continue; }
		FHitResult Hit;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(DCCAttackLock), false, P);
		const bool bHit = GetWorld()->LineTraceSingleByChannel(Hit, From, To, ECC_Visibility, Params);
		if (bHit && Hit.Distance + 40.f < FVector::Dist(From, To))
		{
			const AActor* HitActor = Hit.GetActor();
			const bool bIsTarget = HitActor == E || (HitActor && (HitActor == E->GetOwner() || HitActor->IsAttachedTo(E)));
			if (!bIsTarget) { continue; }
		}
		BestDist = Dist;
		Best = E;
	}
	return Best;
}

void ADCCPlayerController::DoAttack()
{
	APawn* P = GetPawn();
	ADCCPlayerState* PS = GetPlayerState<ADCCPlayerState>();
	if (!P || !PS || !GetWorld()) { return; }
	// The enemy card pauses the world. Left click is also the punch button, so ignore it until play resumes.
	if (GetWorld()->IsPaused()) { return; }
	const UDCCStatsComponent* Mine = P->FindComponentByClass<UDCCStatsComponent>();
	if (Mine && Mine->bDead) { return; }
	ADCCEnemy* Target = FindAttackTarget();
	if (!Target) { return; }
	const float Now = GetWorld()->GetTimeSeconds();
	if (Now - LastAttackTime < AttackCooldown) { return; }
	LastAttackTime = Now;
	FaceTarget(Target);
	UGameplayStatics::ApplyDamage(Target, PS->GetAttackDamage(), this, P, UDamageType::StaticClass());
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
