// see UnderDraw.h. NOT COMPILED YET
#include "UnderDraw.h"
#include "Camera/CameraComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Engine/ExponentialHeightFog.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"
namespace {
constexpr int32 MaxCards = axiom::Under::NGrit + axiom::Under::NVeil + axiom::Under::NGlint + axiom::Under::NSteam;
struct FUnderBytes { const uint8 *P, *End; bool Bad = false; template <class T> T Get() { T v{}; if (P + sizeof(T) > End) { Bad = true; return v; } FMemory::Memcpy(&v, P, sizeof(T)); P += sizeof(T); return v; } float F() { return Get<float>(); } };
FVector UnderWorld(const axiom::Vec& v) { return FVector(v.x, v.z, v.y) * 100.0; }
}
void FUnderDraw::Start() {
  if (Started) return; Started = true; Buf.Init(MaxCards); auto* c = NewObject<UProceduralMeshComponent>(Pawn, TEXT("UnderAir")); c->SetupAttachment(Pawn->GetRootComponent()); c->SetUsingAbsoluteLocation(true); c->SetUsingAbsoluteRotation(true); c->SetCollisionEnabled(ECollisionEnabled::NoCollision); c->SetCastShadow(false); c->bUseAsyncCooking = false; c->SetBoundsScale(1000); c->SetTranslucentSortPriority(1); c->RegisterComponent();
  TArray<int32> I; I.Reserve(MaxCards * 6); for (int32 q = 0; q < MaxCards; q++) for (int32 k : { 0, 1, 2, 0, 2, 3 }) I.Add(q * 4 + k); c->CreateMeshSection_LinearColor(0, Buf.P, I, Buf.N, Buf.U[0], Buf.U[1], Buf.U[2], Buf.U[3], Buf.C, TArray<FProcMeshTangent>(), false, false);
  if (auto* m = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Under/Mat/M_Air.M_Air"))) c->SetMaterial(0, m); else UE_LOG(LogTemp, Error, TEXT("MIRROR missing material M_Air: run tools/unreal/look/ch3.py")); Sheet = c;
}
// a new level or a new connection: Mirror.cpp has destroyed the bodies and put the lamps back
void FUnderDraw::Clear() { for (auto& s : Soft) if (auto* c = s.C.Get()) { c->SetIntensity(s.I0); c->SetVisibility(true); } for (auto& [i, c] : Coats) for (auto& e : c.Edge) if (auto* p = e.Get()) p->DestroyComponent(); Coats.Reset(); Glass.Reset(); Warm.Reset(); Soft.Reset(); Home.Reset(); Fog.Reset(); Lived = -1; Haze[0] = Haze[1] = -1; Looked = false; Dust.Clear(); }
FUnderDraw::FCoat* FUnderDraw::Coat(int32 Item) {
  if (auto* c = Coats.Find(Item)) return c; if (!Pawn->Items.IsValidIndex(Item) || !Pawn->Items[Item].Body) return nullptr; FCoat& C = Coats.Add(Item); auto* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Under/Mat/M_Coat.M_Coat")); UMaterialInstanceDynamic *G = Base ? UMaterialInstanceDynamic::Create(Base, Pawn) : nullptr, *S = nullptr; if (!Base) UE_LOG(LogTemp, Error, TEXT("MIRROR missing material M_Coat"));
  for (auto* p : Pawn->Items[Item].Body->Part[0]) { if (!p) continue; if (!S && p->GetMaterial(0)) S = UMaterialInstanceDynamic::Create(p->GetMaterial(0), Pawn); if (S) p->SetMaterial(0, S); C.Shell.Add(p); if (!G) continue;
    // the same plate once more, hung on the first: it goes wherever that one goes
    auto* e = NewObject<UStaticMeshComponent>(Pawn); e->SetMobility(EComponentMobility::Movable); e->SetupAttachment(p); e->SetStaticMesh(p->GetStaticMesh()); e->SetMaterial(0, G); e->SetCollisionEnabled(ECollisionEnabled::NoCollision); e->SetGenerateOverlapEvents(false); e->SetCastShadow(false); e->SetBoundsScale(1.3f); e->SetTranslucentSortPriority(1); e->SetVisibility(false); e->RegisterComponent(); C.Edge.Add(e); }
  C.Solid = S; C.Ghost = G; if (S) Pawn->Keep.Add(S); if (G) Pawn->Keep.Add(G); return &C;
}
bool FUnderDraw::Take(uint8 Kind, const uint8* B, uint32 N) {
  Start(); if (Kind == 26) return Dust.TakeSteam(B, N); if (Kind == 27) return Dust.TakeDust(B, N); FUnderBytes R{ B, B + N };
  if (Kind == 24) { TSet<UInstancedStaticMeshComponent*> Did; for (int32 n = R.Get<uint16>(); n > 0 && !R.Bad; n--) { const int32 s = R.Get<uint16>(), i = R.Get<uint16>(); float c[3]; for (float& f : c) f = R.F(); auto* p = !R.Bad && Pawn->Items.IsValidIndex(s) ? Pawn->Items[s].Inst : nullptr; if (!p) continue; if (p->NumCustomDataFloats != 3) p->SetNumCustomDataFloats(3); if (i >= p->GetInstanceCount()) continue; for (int32 k = 0; k < 3; k++) p->SetCustomDataValue(i, k, c[k], false); Did.Add(p); } for (auto* p : Did) p->MarkRenderStateDirty(); }
  else if (Kind == 25) for (int32 n = R.Get<uint16>(); n > 0 && !R.Bad; n--) { const int32 i = R.Get<uint16>(); const bool On = R.Get<uint8>() != 0; const float Solid = R.F(), Show = R.F(), Lit = R.F(), Age = R.F(); if (R.Bad) break; auto* c = Coat(i); if (!c) continue; c->On = On; if (auto* m = c->Solid.Get()) m->SetScalarParameterValue(TEXT("Solid"), Solid); if (auto* m = c->Ghost.Get()) m->SetVectorParameterValue(TEXT("Coat"), FLinearColor(Solid, Show, Lit, Age)); }
  else if (Kind == 28) for (int32 n = R.Get<uint16>(); n > 0 && !R.Bad; n--) { const int32 i = R.Get<uint8>(); FLinearColor c; c.R = R.F(); c.G = R.F(); c.B = R.F(); c.A = 1; if (R.Bad || !Pawn->Lamp.IsValidIndex(i)) continue; Warm.Add(i, c); if (auto* l = Pawn->Lamp[i].C) { const float m = FMath::Max3(c.R, c.G, c.B); l->SetLightColor(c / FMath::Max(m, 1e-4f), false); } for (auto& g : Glass) if (g.Lamp == i) g.K = -1; }
  return !R.Bad;
}
// the glass of a lamp (look/ch3.py: actors with the tag lens:<name of the lamp>) burns as strongly as its light
void FUnderDraw::Lenses() {
  if (!Looked) { Looked = true; TMap<FString, int32> At; for (int32 i = 0; i < Pawn->Lamp.Num(); i++) if (auto* l = Pawn->Lamp[i].C) if (auto* a = l->GetOwner()) for (const FName& T : a->Tags) { FString s = T.ToString(); if (s.RemoveFromStart(TEXT("lamp:"))) At.Add(s, i); }
    for (TActorIterator<AActor> A(Pawn->GetWorld()); A; ++A) for (const FName& T : A->Tags) { FString s = T.ToString(); if (s == TEXT("under:home")) { Home.Add(*A); continue; } if (s.RemoveFromStart(TEXT("soft:"))) { if (auto* c = A->FindComponentByClass<ULightComponent>()) { FSoft f; f.C = c; f.Room = FCString::Atoi(*s); f.I0 = c->Intensity; Soft.Add(f); } continue; } if (!s.RemoveFromStart(TEXT("lens:"))) continue; const int32* i = At.Find(s); auto* c = i ? A->FindComponentByClass<UStaticMeshComponent>() : nullptr; if (!c) continue; FGlass g; g.Lamp = *i; g.Mid = c->CreateDynamicMaterialInstance(0); Glass.Add(g); }
    for (TActorIterator<AExponentialHeightFog> A(Pawn->GetWorld()); A; ++A) Fog = A->GetComponent(); }
  for (auto& g : Glass) { const auto& l = Pawn->Lamp[g.Lamp]; if (!l.C || !g.Mid.IsValid()) continue; const float k = l.I0 > 0 ? l.C->Intensity / l.I0 : 0; if (FMath::Abs(k - g.K) < .002f) continue; g.K = k; const FLinearColor c = l.C->GetLightColor(); g.Mid->SetVectorParameterValue(TEXT("Glow"), FLinearColor(c.R * k, c.G * k, c.B * k, 1)); }
}
// power in each room, the things people have brought, and how thick the air is: from the numbers of message 18 (src/unreal/ch3.js: state)
void FUnderDraw::Rooms() {
  if (!Pawn->Coll) return; UWorld* W = Pawn->GetWorld(); auto Num = [&](const TCHAR* N) { return UKismetMaterialLibrary::GetVectorParameterValue(W, Pawn->Coll, N); }; const FLinearColor P = Num(TEXT("power")), F = Num(TEXT("fog")); const float H = Num(TEXT("home")).R, K[7] = { P.R, P.G, P.B, P.A, H, 1, 1 };
  for (auto& s : Soft) { auto* c = s.C.Get(); const float k = K[FMath::Clamp(s.Room, 0, 6)]; if (!c || FMath::Abs(k - s.K) < .004f) continue; s.K = k; c->SetIntensity(s.I0 * k); c->SetVisibility(k > .002f); }
  if (const int32 On = H > .02f; On != Lived) { Lived = On; for (auto& a : Home) if (auto* p = a.Get()) p->SetActorHiddenInGame(!On); }
  if (auto* f = Fog.Get(); f && (FMath::Abs(F.R - Haze[0]) > 1e-5f || FMath::Abs(F.G - Haze[1]) > 1e-5f)) { Haze[0] = F.R; Haze[1] = F.G; f->SetFogDensity(F.R * 12); f->SetSecondFogDensity(F.G * 12); }
}
void FUnderDraw::Draw(const float* C) {
  if (!Started) return; Lenses(); Rooms(); for (auto& [i, c] : Coats) for (int32 k = 0; k < c.Edge.Num(); k++) { auto *e = c.Edge[k].Get(), *s = c.Shell.IsValidIndex(k) ? c.Shell[k].Get() : nullptr; if (!e || !s) continue; const bool On = c.On && s->GetVisibleFlag(); if (e->GetVisibleFlag() != On) e->SetVisibility(On); }
  axiom::Under::Sight Y; Y.O = { C[0], C[1], C[2] }; Y.F = { C[3], C[4], C[5] }; Y.U = { C[6], C[7], C[8] }; Y.R = Y.F.Cross(Y.U); Y.T = C[11]; Y.Hand = Y.O + Y.F * .25f; Y.Hand.y -= .32f; Dust.Build(Y); auto* M = Sheet.Get(); if (!M) return;
  Buf.Used = 0; for (const auto& q : Dust.Cards) { if (Buf.Used >= Buf.Cap) break; const int32 o = Buf.Used++ * 4; for (int32 k = 0; k < 4; k++) { Buf.P[o + k] = UnderWorld(q.P[k]); Buf.U[0][o + k] = FVector2D(q.U[k][0], q.U[k][1]); Buf.U[1][o + k] = FVector2D(q.A[0], q.A[1]); Buf.U[2][o + k] = FVector2D(q.A[2], q.A[3]); Buf.C[o + k] = FLinearColor((q.Id + .5f) / 8.f, 0, 0, 1); } }
  if (!Buf.Used && !Buf.Was) { if (M->GetVisibleFlag()) M->SetVisibility(false); return; } if (!M->GetVisibleFlag()) M->SetVisibility(true); for (int32 i = Buf.Used * 4; i < Buf.Was * 4; i++) Buf.P[i] = FVector::ZeroVector; Buf.Was = Buf.Used; M->UpdateMeshSection_LinearColor(0, Buf.P, Buf.N, Buf.U[0], Buf.U[1], Buf.U[2], Buf.U[3], Buf.C, TArray<FProcMeshTangent>(), false);
}
