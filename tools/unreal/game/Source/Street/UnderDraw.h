// Chapter 3 only: colours of single instances, the coat of the Stalker, steam, sparks and dust, lamps that warm up and their lenses, from messages 24 to 28 (src/unreal/ch3.js). NOT COMPILED YET.
// Nothing here is made until the first of those messages arrives, so other chapters pay nothing. The sums are in Under.h, which is tested without the engine.
#pragma once
#include "Mirror.h"
#include "Under.h"
struct FUnderDraw {
  explicit FUnderDraw(AMirrorPawn* P) : Pawn(P) {}
  bool Take(uint8 Kind, const uint8* B, uint32 N); // false: the message was cut short
  void Draw(const float* C); void Clear();
private:
  struct FCoat { TArray<TWeakObjectPtr<UStaticMeshComponent>> Shell, Edge; TWeakObjectPtr<UMaterialInstanceDynamic> Solid, Ghost; bool On = false; }; // one Stalker: its plates, the same plates again as edges
  struct FGlass { int32 Lamp = -1; TWeakObjectPtr<UMaterialInstanceDynamic> Mid; float K = -1; }; // the glass of one lamp
  struct FSoft { TWeakObjectPtr<ULightComponent> C; int32 Room = 0; float I0 = 0, K = -1; }; // a small lamp that only fills: room 0 hall, 1 to 3 the platforms, 4 what people hung up, 5 and 6 always
  void Start(); void Lenses(); void Rooms(); FCoat* Coat(int32 Item);
  AMirrorPawn* Pawn; bool Started = false, Looked = false; axiom::Under Dust; FQuadBuf Buf; TWeakObjectPtr<UProceduralMeshComponent> Sheet; TMap<int32, FCoat> Coats; TArray<FGlass> Glass; TArray<FSoft> Soft; TArray<TWeakObjectPtr<AActor>> Home; TWeakObjectPtr<class UExponentialHeightFogComponent> Fog; int32 Lived = -1; float Haze[2] = { -1, -1 }; TMap<int32, FLinearColor> Warm;
};
