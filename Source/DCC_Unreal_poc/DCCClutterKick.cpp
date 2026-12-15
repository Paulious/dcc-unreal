#include "DCCClutterKick.h"
#include "DCCInteractable.h"
#include "DCC_Unreal_poc.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

UDCCClutterKick::UDCCClutterKick()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

void UDCCClutterKick::BeginPlay()
{
	Super::BeginPlay();
	ACharacter* OwnerChar = Cast<ACharacter>(GetOwner());
	if (!OwnerChar) { return; }
	if (OwnerChar->GetCapsuleComponent())
	{
		OwnerChar->GetCapsuleComponent()->OnComponentHit.AddDynamic(this, &UDCCClutterKick::OnCapsuleHit);
	}
	// A kicked prop must not shove Carl. That shove was turning him to face the bump.
	if (UCharacterMovementComponent* Move = OwnerChar->GetCharacterMovement())
	{
		Move->bEnablePhysicsInteraction = false;
	}
}

void UDCCClutterKick::OnCapsuleHit(UPrimitiveComponent* HitComp, AActor* OtherActor, UPrimitiveComponent* OtherComp, FVector NormalImpulse, const FHitResult& Hit)
{
	UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(OtherComp);
	if (!ShouldKick(OtherActor, Mesh)) { return; }
	Kick(OtherActor, Mesh, Hit);
}

bool UDCCClutterKick::ShouldKick(AActor* OtherActor, UStaticMeshComponent* Mesh) const
{
	if (!OtherActor || !Mesh || OtherActor == GetOwner()) { return false; }
	if (OtherActor->GetAttachParentActor()) { return false; }
	if (Cast<IDCCInteractable>(OtherActor)) { return false; }
	if (Kicked.Contains(OtherActor)) { return false; }

	const FString MeshName = Mesh->GetStaticMesh() ? Mesh->GetStaticMesh()->GetName() : FString();
	const FString ActorName = OtherActor->GetName();
	static const TCHAR* Solid[] = {
		TEXT("Wall"), TEXT("Ground"), TEXT("Floor"), TEXT("Ceil"), TEXT("Roof"),
		TEXT("Arch"), TEXT("Pillar"), TEXT("Door"), TEXT("Stair"), TEXT("Bars"),
		TEXT("Gate"), TEXT("Column")
	};
	for (const TCHAR* Token : Solid)
	{
		if (MeshName.Contains(Token) || ActorName.Contains(Token)) { return false; }
	}

	// World bounds. A pot or crate is small. A wall module or floor tile is not.
	const FVector Extent = OtherActor->GetComponentsBoundingBox(true).GetExtent();
	if (Extent.X > 90.f || Extent.Y > 90.f || Extent.Z > 140.f) { return false; }
	if (Extent.GetMax() < 4.f) { return false; }
	return true;
}

void UDCCClutterKick::Kick(AActor* OtherActor, UStaticMeshComponent* Mesh, const FHitResult& Hit)
{
	ACharacter* OwnerChar = Cast<ACharacter>(GetOwner());
	if (!OwnerChar) { return; }
	Kicked.Add(OtherActor);

	TInlineComponentArray<UPrimitiveComponent*> Prims;
	OtherActor->GetComponents(Prims);
	for (UPrimitiveComponent* Prim : Prims)
	{
		Prim->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	}

	FVector Dir = -Hit.ImpactNormal;
	Dir.Z = 0.f;
	Dir = Dir.GetSafeNormal();
	if (Dir.IsNearlyZero())
	{
		Dir = OwnerChar->GetVelocity().GetSafeNormal2D();
		if (Dir.IsNearlyZero()) { Dir = OwnerChar->GetActorForwardVector().GetSafeNormal2D(); }
	}

	Mesh->SetMobility(EComponentMobility::Movable);
	Mesh->SetSimulatePhysics(true);
	if (Mesh->IsSimulatingPhysics())
	{
		Mesh->SetLinearDamping(2.f);
		Mesh->SetAngularDamping(2.f);
		Mesh->AddImpulse(Dir * 480.f + FVector(0.f, 0.f, 140.f), NAME_None, true);
	}
	else
	{
		OtherActor->SetActorLocation(OtherActor->GetActorLocation() + Dir * 80.f, false, nullptr, ETeleportType::TeleportPhysics);
	}

	HoldFacing(OwnerChar);
	UE_LOG(LogDCC, Verbose, TEXT("Kicked clutter %s"), *OtherActor->GetName());
}

void UDCCClutterKick::HoldFacing(ACharacter* OwnerChar)
{
	UCharacterMovementComponent* Move = OwnerChar->GetCharacterMovement();
	UWorld* World = GetWorld();
	if (!Move || !World) { return; }
	if (!bHoldingFacing)
	{
		SavedRotationRate = Move->RotationRate;
		bHoldingFacing = true;
	}
	// Movement turns the body to match a sideways slide. Freeze that for a moment and keep the walk direction.
	Move->RotationRate.Yaw = 0.f;
	FaceLockUntil = World->GetTimeSeconds() + 0.35f;
	SetComponentTickEnabled(true);
	ApplyWishFacing(OwnerChar);
}

void UDCCClutterKick::ApplyWishFacing(ACharacter* OwnerChar)
{
	UCharacterMovementComponent* Move = OwnerChar->GetCharacterMovement();
	if (!Move) { return; }
	Move->RotationRate.Yaw = 0.f;
	const FVector Wish = OwnerChar->GetLastMovementInputVector().GetSafeNormal2D();
	if (Wish.IsNearlyZero()) { return; }
	const float Z = Move->Velocity.Z;
	const float Speed = Move->Velocity.Size2D();
	Move->Velocity = FVector(Wish.X * Speed, Wish.Y * Speed, Z);
	FRotator Face = OwnerChar->GetActorRotation();
	Face.Yaw = Wish.ToOrientationRotator().Yaw;
	OwnerChar->SetActorRotation(Face);
}

void UDCCClutterKick::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	ACharacter* OwnerChar = Cast<ACharacter>(GetOwner());
	UWorld* World = GetWorld();
	if (!OwnerChar || !World || World->GetTimeSeconds() > FaceLockUntil)
	{
		ReleaseFacing(OwnerChar);
		return;
	}
	ApplyWishFacing(OwnerChar);
}

void UDCCClutterKick::ReleaseFacing(ACharacter* OwnerChar)
{
	if (bHoldingFacing)
	{
		if (OwnerChar)
		{
			if (UCharacterMovementComponent* Move = OwnerChar->GetCharacterMovement())
			{
				Move->RotationRate = SavedRotationRate;
			}
		}
		bHoldingFacing = false;
	}
	SetComponentTickEnabled(false);
}
