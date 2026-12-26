// Draws what the running game sends (src/unreal/mirror.js). The rules live there; this side only shows them.
#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/Pawn.h"
#include "Mirror.generated.h"

class UCameraComponent; class UStaticMeshComponent; class UInstancedStaticMeshComponent; class UPoseableMeshComponent; class UProceduralMeshComponent; class UPointLightComponent; class ULightComponent; class UMaterialInstanceDynamic; class UStaticMesh; class UTexture2D; class USpotLightComponent; class UMaterialParameterCollection; class FSocket; struct FFloodDraw; struct FUnderDraw;

UCLASS() class STREET_API AMirrorMode : public AGameModeBase { GENERATED_BODY() public: AMirrorMode(); };

struct FBody { TArray<UStaticMeshComponent*> Part[3]; UMaterialInstanceDynamic* Mid[3] = { nullptr, nullptr, nullptr }; TArray<uint8> Gone; };
// what bends: people, cables, a sleeve. One component per level of detail, one of them shown; J: every joint as last sent, in the space of the whole
struct FBend { TArray<UPoseableMeshComponent*> Lod; TArray<TArray<int32>> Map; TArray<FTransform> J; FTransform Root = FTransform::Identity; int32 Shown = -1; bool View = false; /* carried: hangs on the camera like the gun */ };
struct FMirrorItem { uint8 Kind = 0; FString Key; bool View = false; UStaticMeshComponent* Mesh = nullptr; UMaterialInstanceDynamic* Mid = nullptr; UInstancedStaticMeshComponent* Inst = nullptr; FBody* Body = nullptr; int32 Part = 0; FBend* Bend = nullptr; };
struct FLamp { ULightComponent* C = nullptr; float I0 = 0; FVector D0 = FVector::ZeroVector; bool Sweeps = false; FVector Sent = FVector::ZeroVector; };
struct FPoolCopy { int32 Floats = 0; TArray<float> V; };
struct FQuadBuf { TArray<FVector> P, N; TArray<FVector2D> U[4]; TArray<FLinearColor> C; int32 Cap = 0, Used = 0, Was = 0; void Init(int32 Quads); };

UCLASS() class STREET_API AMirrorPawn : public APawn {
  GENERATED_BODY()
public:
  AMirrorPawn();
  virtual void BeginPlay() override; virtual void EndPlay(const EEndPlayReason::Type R) override; virtual void Tick(float Dt) override;
  UPROPERTY() TObjectPtr<UCameraComponent> Cam; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxAdd; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxSoft; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxViewAdd; UPROPERTY() TObjectPtr<UProceduralMeshComponent> FxViewSoft;
  UPROPERTY() TObjectPtr<UPointLightComponent> Fill; UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Flash; UPROPERTY() TArray<TObjectPtr<UPoseableMeshComponent>> Hand; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Shell; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> ShellMid; UPROPERTY() TArray<TObjectPtr<UObject>> Keep; UPROPERTY() TObjectPtr<UMaterialParameterCollection> Coll; UPROPERTY() TObjectPtr<USpotLightComponent> Torch;
  UPROPERTY() TArray<TObjectPtr<UObject>> FloodKeep; FFloodDraw* Flood = nullptr; // chapter 2, messages 20 to 23: FloodDraw.h (NOT COMPILED YET)
  FUnderDraw* Under = nullptr; // chapter 3, messages 24 to 28: UnderDraw.h (NOT COMPILED YET)
private:
  friend struct FUnderDraw;
  void Net(); bool Message(const uint8* B, int32 N); void Names(const FString& Json); void Clear(); void Effects(); void Lamps(); void Note(const FString& S); void SpawnBend(FMirrorItem& I, int32 Lods); void Pose(FBend& B); void State(int32 i, const float* V, int32 N); void Lantern();
  UStaticMesh* Find(const FString& Key); UStaticMeshComponent* Spawn(const FString& Key, bool View);
  FSocket* Listen = nullptr; FSocket* Peer = nullptr; TArray<uint8> In; int32 At = 0; uint32 Seq = 0; double Noted = 0; int32 Frames = 0; float Worst = 0;
  TArray<FMirrorItem> Items; TArray<TUniquePtr<FBody>> Bodies; TArray<TUniquePtr<FBend>> Bends; TArray<FString> StateName; float Tor[4] = { 0 }, Beam[3] = { 0, 0, -1 }, TorC[4] = { 1, 1, 1, 1 }; bool TorNew = false; float ExpTo = 0, ExpAt = 0; TArray<FString> LampId; TArray<FLamp> Lamp; TMap<FString, UStaticMesh*> Meshes; TArray<TArray<float>> HandM; bool HandNew = false;
  float C[26] = { 0 }; bool Have = false; FPoolCopy Pool[8]; TArray<float> Quads; TArray<uint8> QuadKind; float Air[61] = { 0 }; FQuadBuf Add, Soft, VAdd, VSoft; float Hes = 0, Clock = 0;
};
