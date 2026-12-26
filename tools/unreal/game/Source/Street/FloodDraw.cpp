// see FloodDraw.h. NOT COMPILED YET
#include "FloodDraw.h"
#include "Camera/CameraComponent.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "ProceduralMeshComponent.h"
#include "RenderingThread.h"
#include "RHICommandList.h"
#include "TextureResource.h"
using V3 = FVector3f;
namespace {
constexpr int32 PoolSize = 620, PoolFloats = 20, WirePts = 56, Sides = 6;
struct FBytes { const uint8 *P, *End; bool Bad = false; template <class T> T Get() { T v{}; if (P + sizeof(T) > End) { Bad = true; return v; } FMemory::Memcpy(&v, P, sizeof(T)); P += sizeof(T); return v; } float F() { return Get<float>(); } };
FVector World(const V3& v) { return FVector(v.X, v.Z, v.Y) * 100.0; }
FVector Before(const V3& v) { return FVector(-v.Z, v.X, v.Y) * 100.0; } // eye space: the game looks down -z
float Smooth(float a, float b, float x) { const float t = FMath::Clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3 - 2 * t); }
float Hash(float n) { const float x = FMath::Sin(n * 78.233f + 3.1f) * 43758.5453f; return x - FMath::FloorToFloat(x); }
struct FLens { V3 O, R, U, F; float Dep(const V3& p) const { return (p - O).Dot(F); } FVector2f Scr(const V3& p) const { const V3 d = p - O; const float z = FMath::Max(d.Dot(F), .02f); return FVector2f(d.Dot(R) / z, d.Dot(U) / z); } };
const float QX[4] = { -1, 1, 1, -1 }, QY[4] = { -1, -1, 1, 1 };
struct FSpl { FVector P[4]; FVector2D UV[4]; FVector2D A, B[4], D; float Dep; };
void Vert(FQuadBuf& Q, int32 i, const FVector& P, const FVector2D& U0, const FVector2D& A, const FVector2D& B, const FVector2D& D, float Id) { Q.P[i] = P; Q.U[0][i] = U0; Q.U[1][i] = A; Q.U[2][i] = B; Q.U[3][i] = D; Q.C[i] = FLinearColor((Id + .5f) / 8.f, 0, 0, 1); }
void Show(UProceduralMeshComponent* M, FQuadBuf& Q) {
  if (!M) return; if (!Q.Used && !Q.Was) { if (M->GetVisibleFlag()) M->SetVisibility(false); return; } if (!M->GetVisibleFlag()) M->SetVisibility(true);
  for (int32 i = Q.Used * 4; i < Q.Was * 4; i++) Q.P[i] = FVector::ZeroVector; Q.Was = Q.Used; M->UpdateMeshSection_LinearColor(0, Q.P, Q.N, Q.U[0], Q.U[1], Q.U[2], Q.U[3], Q.C, TArray<FProcMeshTangent>(), false);
}
}
UProceduralMeshComponent* FFloodDraw::Sheet(const TCHAR* Name, const TCHAR* Mat, FQuadBuf& Q, int32 Cap, bool View) {
  Q.Init(Cap); auto* c = NewObject<UProceduralMeshComponent>(Pawn, Name); c->SetupAttachment(View ? static_cast<USceneComponent*>(Pawn->Cam.Get()) : Pawn->GetRootComponent()); if (!View) { c->SetUsingAbsoluteLocation(true); c->SetUsingAbsoluteRotation(true); }
  c->SetCollisionEnabled(ECollisionEnabled::NoCollision); c->SetCastShadow(false); c->bUseAsyncCooking = false; c->SetBoundsScale(1000); if (View) c->FirstPersonPrimitiveType = EFirstPersonPrimitiveType::FirstPerson; c->RegisterComponent();
  TArray<int32> I; I.Reserve(Cap * 6); for (int32 q = 0; q < Cap; q++) for (int32 k : { 0, 1, 2, 0, 2, 3 }) I.Add(q * 4 + k); c->CreateMeshSection_LinearColor(0, Q.P, I, Q.N, Q.U[0], Q.U[1], Q.U[2], Q.U[3], Q.C, TArray<FProcMeshTangent>(), false, false);
  auto Find = [&](const TCHAR* Dir) { return LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/%s/Mat/%s.%s"), Dir, Mat, Mat)); }; auto* m = Find(TEXT("Flood")); if (!m) m = Find(TEXT("Under")); // each chapter's script makes its own copy
  if (m) c->SetMaterial(0, m); else UE_LOG(LogTemp, Error, TEXT("MIRROR missing material %s"), Mat); return c;
}
// the string and the clicker's light alone: chapter 3 has no water, and nothing of the flood is loaded there
void FFloodDraw::Light() {
  if (Lit) return; Lit = true; StrM = Sheet(TEXT("Cord"), TEXT("M_Cord"), Str, 8 * Sides, false); StrM->SetCastShadow(true); HckM = Sheet(TEXT("ClickerLight"), TEXT("M_Hack"), Hck, WirePts + 1, false); BeadM = Sheet(TEXT("ClickerBead"), TEXT("M_Hack"), Bead, 1, true); HckM->SetTranslucentSortPriority(2); BeadM->SetTranslucentSortPriority(4);
}
void FFloodDraw::Start() {
  if (Started) return; Started = true; Pool.SetNumZeroed(PoolSize * PoolFloats);
  SplM = Sheet(TEXT("FloodSplash"), TEXT("M_Splash"), Spl, PoolSize, false); SplM->SetTranslucentSortPriority(1);
  auto* r = LoadObject<UTextureRenderTarget2D>(nullptr, TEXT("/Game/Flood/Water/RT_waves.RT_waves")); auto* n = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Flood/Water/MPC_Flood.MPC_Flood")); RT = r; Num = n; Pawn->FloodKeep.Add(r); Pawn->FloodKeep.Add(n); if (!r || !n) UE_LOG(LogTemp, Error, TEXT("MIRROR no water: run tools/unreal/look/ch2.py"));
  for (TActorIterator<AActor> A(Pawn->GetWorld()); A; ++A) if (A->ActorHasTag(TEXT("flood:patch"))) Patch = *A;
}
// a new level: the waves start flat, nothing splashes, the zones are asked for again
void FFloodDraw::Clear() { Hack = 0; Cord.Reset(); if (!Started) return; Waves.Init(Waves.N, Waves.Size, Waves.C); FMemory::Memzero(Pool.GetData(), Pool.Num() * sizeof(float)); Low = -1; Fresh = Waves.N > 0; }
// the roof stands beside the street in the same space, eight metres lower: only one of the two is there at a time, lamps and fog with it
void FFloodDraw::Zones() { for (TActorIterator<AActor> A(Pawn->GetWorld()); A; ++A) { const bool Roof = A->ActorHasTag(TEXT("zone:roof")); if (!Roof && !A->ActorHasTag(TEXT("zone:street"))) continue; const bool On = Roof == (Low == 1); A->SetActorHiddenInGame(!On); if (auto* c = A->GetRootComponent()) c->SetVisibility(On, true); } }
bool FFloodDraw::Take(uint8 Kind, const uint8* B, uint32 N) {
  Light(); if (Kind < 22) Start(); FBytes R{ B, B + N };
  if (Kind == 20) { Clock = R.F(); const int32 L = R.Get<uint8>(); Level = R.F(); LowLevel = R.F(); const int32 G = R.Get<uint16>(); const float Size = R.F(), Cc = R.F(); if (R.Bad || G < 8 || G > 2048) return false; if (Waves.N != G || Waves.Size != Size) Waves.Init(G, Size, Cc); Waves.C = Cc;
    if (L != Low) { Low = L; Zones(); }
    for (int32 s = R.Get<uint16>(); s > 0 && !R.Bad; s--) { const float x = R.F(), z = R.F(); float D[255 * 4]; const int32 c = R.Get<uint8>(); for (int32 i = 0; i < c * 4; i++) D[i] = R.F(); if (!R.Bad) { Waves.Step(x, z, D, c); Fresh = true; } } }
  else if (Kind == 21) for (int32 n = R.Get<uint16>(); n > 0 && !R.Bad; n--) { const int32 i = R.Get<uint16>(); float v[PoolFloats]; for (float& f : v) f = R.F(); if (!R.Bad && i < PoolSize) FMemory::Memcpy(&Pool[i * PoolFloats], v, sizeof(v)); }
  else if (Kind == 22) { Cord.Reset(); for (int32 n = R.Get<uint16>(); n > 0 && !R.Bad; n--) { V3 p; p.X = R.F(); p.Y = R.F(); p.Z = R.F(); Cord.Add(p); } }
  else if (Kind == 23) { Hack = R.Get<uint8>(); for (float& f : Hk) f = R.F(); }
  return !R.Bad;
}
void FFloodDraw::Upload() { // height, slope to +x, slope to +z
  auto* r = RT.Get(); const int32 N = Waves.N; if (!Fresh || !r || !N) return; if (r->SizeX != N) { UE_LOG(LogTemp, Error, TEXT("MIRROR RT_waves is %d, the game sends %d"), r->SizeX, N); return; } Fresh = false; auto* Res = r->GameThread_GetRenderTargetResource(); if (!Res) return;
  TArray<FFloat16Color> T; T.SetNumUninitialized(N * N); const float k = .5f / Waves.Dx(); for (int32 j = 0; j < N; j++) for (int32 i = 0; i < N; i++) { auto H = [&](int32 a, int32 b) { return Waves.H[FMath::Clamp(b, 0, N - 1) * N + FMath::Clamp(a, 0, N - 1)]; }; T[j * N + i] = FFloat16Color(FLinearColor(H(i, j), (H(i + 1, j) - H(i - 1, j)) * k, (H(i, j + 1) - H(i, j - 1)) * k, 1)); }
  ENQUEUE_RENDER_COMMAND(FloodWaves)([Res, N, T = MoveTemp(T)](FRHICommandListImmediate& L) { FRHITexture* X = Res->GetRenderTargetTexture(); if (!X) return; L.Transition(FRHITransitionInfo(X, ERHIAccess::Unknown, ERHIAccess::CopyDest)); L.UpdateTexture2D(X, 0, FUpdateTextureRegion2D(0, 0, 0, 0, N, N), N * sizeof(FFloat16Color), reinterpret_cast<const uint8*>(T.GetData())); L.Transition(FRHITransitionInfo(X, ERHIAccess::CopyDest, ERHIAccess::SRVMask)); });
}
void FFloodDraw::Draw(const float* C) {
  if (!Lit) return; if (Started) Upload(); UWorld* World_ = Pawn->GetWorld();
  if (auto* n = Num.Get()) { UKismetMaterialLibrary::SetVectorParameterValue(World_, n, TEXT("Grid"), FLinearColor(Waves.X, Waves.Z, Waves.Size > 0 ? 1 / Waves.Size : 0, Waves.N > 0 && Low != 1 ? 1 : 0)); UKismetMaterialLibrary::SetVectorParameterValue(World_, n, TEXT("Now"), FLinearColor(Clock, Low == 1 ? 1 : 0, Low == 1 ? LowLevel : Level, 0)); }
  if (auto* p = Patch.Get()) p->SetActorLocation(World(V3(Waves.X, Level, Waves.Z)));
  const float T = C[11]; FLens Y; Y.O = V3(C[0], C[1], C[2]); Y.F = V3(C[3], C[4], C[5]); Y.U = V3(C[6], C[7], C[8]); Y.R = Y.F.Cross(Y.U);
  // ---- splashes: the sums of the vertex shader in src/weapons/flood.js
  TArray<FSpl> S; for (int32 i = 0; i < PoolSize && Started; i++) { const float* v = &Pool[i * PoolFloats]; const float *aV = v + 4, *aT = v + 8, *aC = v + 12, *aK = v + 16; if (aT[1] <= 0) continue; const float t = T - aT[0], k = t / aT[1]; if (k < 0 || k > 1) continue; const V3 P0(v[0], v[1], v[2]), V0(aV[0], aV[1], aV[2]);
    auto At = [&](float u) { V3 p = P0 + V0 * ((1 - FMath::Exp(-aK[3] * u)) / FMath::Max(aK[3], 1e-4f)); p.Y -= aV[3] * .5f * u * u; return p; }; FSpl q; q.A = FVector2D(aK[0], aK[1]); q.D = FVector2D(aC[0], aC[1]);
    if (aK[0] < .5f) { const V3 a = At(t), b = At(FMath::Max(0.f, t - aK[2])); if (a.Y < v[3] || Y.Dep(a) < .08f) continue; const FVector2f d = Y.Scr(a) - Y.Scr(b); FVector2f s(-d.Y + 1e-5f, d.X); s /= FMath::Max(s.Size(), 1e-9f); for (int32 c = 0; c < 4; c++) { const V3 m = FMath::Lerp(b, a, QY[c] * .5f + .5f); const float w = FMath::Max(aT[2], Y.Dep(m) * .0012f); q.P[c] = World(m + Y.R * ((s.X * QX[c] + s.Y * QY[c]) * w) + Y.U * ((s.Y * QX[c] - s.X * QY[c]) * w)); q.UV[c] = FVector2D(QX[c], QY[c]); q.B[c] = FVector2D(k, FMath::Min(1.f, aT[2] / w + .35f)); } q.Dep = Y.Dep(a); }
    else if (aK[0] < 1.5f) { const float up = 1 - FMath::Square(1 - FMath::Min(1.f, k * 2.4f)), fall = FMath::Max(0.f, k - .42f) / .58f, h = aV[1] * up * (1 - .45f * fall * fall); V3 r = Y.O - P0; r = V3(r.Z, 0, -r.X).GetSafeNormal(); for (int32 c = 0; c < 4; c++) { const float y = QY[c] * .5f + .5f, w = FMath::Lerp(aT[2], aT[3], k) * FMath::Lerp(1.f, aV[3], y); q.P[c] = World(P0 + r * (QX[c] * w) + V3(aV[0] * y * h, y * h - .02f, aV[2] * y * h)); q.UV[c] = FVector2D(QX[c], y); q.B[c] = FVector2D(k, h); } q.Dep = Y.Dep(P0); if (q.Dep < -1) continue; }
    else { V3 p = At(t); p.Y = FMath::Max(p.Y, v[3]); q.Dep = Y.Dep(p); if (q.Dep < .05f) continue; const float s = FMath::Lerp(aT[2], aT[3], 1 - (1 - k) * (1 - k)), an = aK[1] * 6.28f + aK[2] * t, ca = FMath::Cos(an), sa = FMath::Sin(an); for (int32 c = 0; c < 4; c++) { q.P[c] = World(p + Y.R * ((ca * QX[c] - sa * QY[c]) * s) + Y.U * ((sa * QX[c] + ca * QY[c]) * s)); q.UV[c] = FVector2D(QX[c], QY[c]); q.B[c] = FVector2D(k, Smooth(.1f, .5f, q.Dep)); } }
    S.Add(q); }
  S.Sort([](const FSpl& a, const FSpl& b) { return a.Dep > b.Dep; }); Spl.Used = 0; for (const FSpl& q : S) { const int32 o = Spl.Used++ * 4; for (int32 c = 0; c < 4; c++) Vert(Spl, o + c, q.P[c], q.UV[c], q.A, q.B[c], q.D, 0); } Show(SplM, Spl);
  // ---- the clicker: a wire of light, rings that close, the bead. Hk: from 3, to 3, wire 4 (strength, lock, cold, seed), then twice (place 3, size; lock, strength, mode, age), bead 3 + 1
  Hck.Used = Bead.Used = 0; if (Hack & 1) { const V3 A(Hk[0], Hk[1], Hk[2]), B(Hk[3], Hk[4], Hk[5]); const float *K = Hk + 6, L = (B - A).Size(); const V3 d = (B - A) / FMath::Max(L, 1e-4f), s = d.Cross(V3(0, 1, 0)).GetSafeNormal(), u = s.Cross(d);
    auto At = [&](float t) { const float e = FMath::Sin(3.1416f * t), q = FMath::FloorToFloat(T * 26), am = (.030f + .10f * (1 - K[1])) * e * FMath::Min(1.f, L * .16f), j = (1.6f - K[1]) * .7f, f = FMath::FloorToFloat(t * 26); const float n = FMath::Sin(t * 9 - T * 11 + K[3]) + .6f * FMath::Sin(t * 23 + T * 17) + (Hash(f + q * 7) - .5f) * j, m = FMath::Cos(t * 7 + T * 9) + .6f * FMath::Sin(t * 19 - T * 21 + K[3]) + (Hash(f + q * 3) - .5f) * j; return A + (B - A) * t + (s * n + u * m) * am - V3(0, .05f, 0) * (e * L * .2f * (1 - K[1])); };
    V3 Lft[WirePts], Rgt[WirePts]; float Tt[WirePts]; bool Ok[WirePts]; for (int32 i = 0; i < WirePts; i++) { const float t = i / float(WirePts - 1); const V3 p = At(t); const FVector2f e = t > .985f ? Y.Scr(p) - Y.Scr(At(t - .012f)) : Y.Scr(At(FMath::Min(1.f, t + .012f))) - Y.Scr(p); FVector2f n(-e.Y + 1e-6f, e.X + 1e-6f); n /= FMath::Max(n.Size(), 1e-9f); const float w = FMath::Max(.0010f, Y.Dep(p) * .0034f); const V3 o = (Y.R * n.X + Y.U * n.Y) * w; Lft[i] = p - o; Rgt[i] = p + o; Tt[i] = t; Ok[i] = Y.Dep(p) > .05f; }
    for (int32 i = 1; i < WirePts; i++) { if (!Ok[i] || !Ok[i - 1]) continue; const int32 o = Hck.Used++ * 4; const FVector2D a(T, K[1]), b(K[0], K[2]); Vert(Hck, o, World(Lft[i - 1]), FVector2D(-1, Tt[i - 1]), a, b, FVector2D(T, 0), 0); Vert(Hck, o + 1, World(Rgt[i - 1]), FVector2D(1, Tt[i - 1]), a, b, FVector2D(T, 0), 0); Vert(Hck, o + 2, World(Rgt[i]), FVector2D(1, Tt[i]), a, b, FVector2D(T, 0), 0); Vert(Hck, o + 3, World(Lft[i]), FVector2D(-1, Tt[i]), a, b, FVector2D(T, 0), 0); } }
  for (int32 r = 0; r < 2; r++) if (Hack & (2 << r)) { const float* q = Hk + 10 + r * 8; V3 p(q[0], q[1], q[2]); const float D = Y.Dep(p); if (D < .1f) continue; p += (Y.O - p).GetSafeNormal() * FMath::Min(.55f, D * .3f); const int32 o = Hck.Used++ * 4; for (int32 c = 0; c < 4; c++) Vert(Hck, o + c, World(p + Y.R * (QX[c] * q[3]) + Y.U * (QY[c] * q[3])), FVector2D(QX[c], QY[c]), FVector2D(q[4], q[5]), FVector2D(q[6], q[7]), FVector2D(T, 0), 1); }
  if (Hack & 8) { const V3 p(Hk[26], Hk[27], Hk[28] + .004f); Bead.Used = 1; for (int32 c = 0; c < 4; c++) Vert(Bead, c, Before(p + V3(QX[c], QY[c], 0) * .034f), FVector2D(QX[c], QY[c]), FVector2D(Hk[29], 0), FVector2D(0, 0), FVector2D(T, 0), 2); } Show(HckM, Hck); Show(BeadM, Bead);
  // ---- the string, 4.2 mm in radius as in src/people/button.js
  Str.Used = 0; float Run = 0; for (int32 i = 1; i < Cord.Num() && Str.Used + Sides <= Str.Cap; i++) { const V3 a = Cord[i - 1], b = Cord[i]; auto Way = [&](int32 k) { return (Cord[FMath::Min(k + 1, Cord.Num() - 1)] - Cord[FMath::Max(k - 1, 0)]).GetSafeNormal(); }; auto Ring = [&](int32 k, int32 s) { const V3 d = Way(k), x = (FMath::Abs(d.Y) > .9f ? d.Cross(V3(1, 0, 0)) : d.Cross(V3(0, 1, 0))).GetSafeNormal(), y = d.Cross(x); const float an = s * 2 * PI / Sides; return x * FMath::Cos(an) + y * FMath::Sin(an); }; const float L = (b - a).Size();
    for (int32 s = 0; s < Sides; s++) { const int32 o = Str.Used++ * 4; const V3 n[4] = { Ring(i - 1, s), Ring(i - 1, s + 1), Ring(i, s + 1), Ring(i, s) }; for (int32 c = 0; c < 4; c++) { Vert(Str, o + c, World((c < 2 ? a : b) + n[c] * .0042f), FVector2D((s + (c == 1 || c == 2)) / float(Sides), Run + (c < 2 ? 0 : L)), FVector2D(0, 0), FVector2D(0, 0), FVector2D(0, 0), 0); Str.N[o + c] = FVector(n[c].X, n[c].Z, n[c].Y); } } Run += L; } Show(StrM, Str);
}
