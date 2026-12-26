// Draws what the running game sends (src/unreal/mirror.js). The rules live there; this side only shows them.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Pawn.h"
#include "Mirror.generated.h"

class UCameraComponent; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UPoseableMeshComponent; class UProceduralMeshComponent; class UPointLightComponent; class ULightComponent; class UMaterialInstanceDynamic; class UStaticMesh; class UTexture2D; class FSocket; struct FFloodDraw;

UCLASS() class STREET_API AMirrorMode : public AGameModeBase { GENERATED_BODY() public: AMirrorMode(); };

struct FBody { TArray<UStaticMeshComponent*> Part[3]; UMaterialInstanceDynamic* Mid[3] = { nullptr, nullptr, nullptr }; TArray<uint8> Gone; };
struct FMirrorItem { uint8 Kind = 0; FString Key; bool View = false; UStaticMeshComponent* Mesh = nullptr; UMaterialInstanceDynamic* Mid = nullptr; UInstancedStaticMeshComponent* Inst = nullptr; FBody* Body = nullptr; int32 Part = 0; };
struct FLamp { ULightComponent* C = nullptr; float I0 = 0; FVector D0 = FVector::ZeroVector; bool Sweeps = false; FVector Sent = FVector::ZeroVector; };
struct FPoolCopy { int32 Floats = 0; TArray<float> V; };
struct FQuadBuf { TArray<FVector> P, N; TArray<FVector2D> U[4]; TArray<FLinearColor> C; int32 Cap = 0, Used = 0, Was = 0; void Init(int32 Quads); };

UCLASS() class STREET_API AMirrorPawn : public APawn {
  GENERATED_BODY()
public:
  AMirrorPawn();
  virtual void BeginPlay() override; virtual void EndPlay(const EEndPlayReason::Type R) override; virtual void Tick(float Dt) override;
  UPROPERTY() TObjectPtr<UCameraComponent> Cam; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxAdd; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxSoft; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxViewAdd; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxViewSoft;
  UPROPERTY() TObjectPtr<UPointLightComponent> Fill; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Flash; UPROPERTY() TArray<TObjectPtr<UPoseableMeshComponent>> Hand; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Shell; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> ShellMid; UPROPERTY() TArray<TObjectPtr<UObject>> Keep;
  UPROPERTY() TArray<TObjectPtr<UObject>> FloodKeep; FFloodDraw* Flood = nullptr; // chapter 2, messages 20 to 23: FloodDraw.h (NOT COMPILED YET)
private:
  void Net(); bool Message(const uint8* B, int32 N); void Names(const FString& Json); void Clear(); void Effects(); void Lamps(); void Note(const FString& S);
  UStaticMesh* Find(const FString& Key); UStaticMeshComponent* Spawn(const FString& Key, bool View);
  FSocket* Listen = nullptr; FSocket* Peer = nullptr; TArray<uint8> In; int32 At = 0; uint32 Seq = 0; double Noted = 0; int32 Frames = 0; float Worst = 0;
  TArray<FMirrorItem> Items; TArray<TUniquePtr<FBody>> Bodies; TArray<FString> LampId; TArray<FLamp> Lamp; TMap<FString, UStaticMesh*> Meshes; TArray<TArray<float>> HandM; bool HandNew = false;
  float C[26] = { 0 }; bool Have = false; FPoolCopy Pool[8]; TArray<float> Quads; TArray<uint8> QuadKind; float Air[61] = { 0 }; FQuadBuf Add, Soft, VAdd, VSoft; float Hes = 0, Clock = 0;
};
