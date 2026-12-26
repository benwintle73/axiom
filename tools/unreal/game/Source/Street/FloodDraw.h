// The flood's waves, its splashes (chapter 2, messages 20 and 21), the string and the clicker's light (chapters 2 and 3, messages 22 and 23), from src/unreal/ch2.js. NOT COMPILED YET: checked only against stand-in headers.
// Nothing here is made until the first of those messages arrives, so other chapters pay nothing.
#pragma once
#include "Mirror.h"
#include "Flood.h"
class UTextureRenderTarget2D; class UMaterialParameterCollection;
struct FFloodDraw {
  explicit FFloodDraw(AMirrorPawn* P) : Pawn(P) {}
  bool Take(uint8 Kind, const uint8* B, uint32 N); // false: the message was cut short
  void Draw(const float* C); void Clear();
private:
  void Light(); void Start(); void Zones(); void Upload(); UProceduralMeshComponent* Sheet(const TCHAR* Name, const TCHAR* Mat, FQuadBuf& Q, int32 Cap, bool View);
  AMirrorPawn* Pawn; bool Lit = false, Started = false, Fresh = false; int32 Low = -1; float Clock = 0, Level = .25f, LowLevel = -8;
  axiom::Waves Waves; TWeakObjectPtr<UTextureRenderTarget2D> RT; TWeakObjectPtr<UMaterialParameterCollection> Num; TWeakObjectPtr<AActor> Patch;
  TArray<float> Pool; FQuadBuf Spl, Hck, Bead, Str; UProceduralMeshComponent *SplM = nullptr, *HckM = nullptr, *BeadM = nullptr, *StrM = nullptr;
  TArray<FVector3f> Cord; uint8 Hack = 0; float Hk[30] = { 0 };
};
