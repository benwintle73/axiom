#include "Mirror.h"
#include "FloodDraw.h"
#include "Glass.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/LightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Light.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "ImageUtils.h"
#include "Interfaces/IPv4/IPv4Address.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "ProceduralMeshComponent.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SocketSubsystem.h"
#include "Sockets.h"

// ---- the game counts in metres, y up; Unreal in centimetres, z up. Swapping y and z also turns right-handed into left-handed, so no mesh has to be flipped
using V3 = FVector3f;
static FORCEINLINE FVector W(const V3& v) { return FVector(v.X, v.Z, v.Y) * 100.0; }              // a place in the world
static FORCEINLINE FVector WD(const V3& v) { return FVector(v.X, v.Z, v.Y); }                     // a direction
static FORCEINLINE FVector E(const V3& v) { return FVector(-v.Z, v.X, v.Y) * 100.0; }             // a place in front of the eye (the game looks down -z)
static FTransform Matrix(const float* m, bool Eye) { // three rows of four, as sent
  auto Col = [&](int c) { V3 v(m[c], m[4 + c], m[8 + c]); return Eye ? FVector(-v.Z, v.X, v.Y) : WD(v); };
  FMatrix M(FPlane(Col(0), 0), FPlane(Col(2), 0), FPlane(Col(1), 0), FPlane(Col(3) * 100.0, 1)); return FTransform(M);
}
struct FRead {
  const uint8* P; const uint8* End; bool Bad = false;
  template <class T> T Get() { T v{}; if (P + sizeof(T) > End) { Bad = true; return v; } FMemory::Memcpy(&v, P, sizeof(T)); P += sizeof(T); return v; }
  float F() { return Get<float>(); } uint8 U1() { return Get<uint8>(); } uint16 U2() { return Get<uint16>(); } int16 S2() { return Get<int16>(); }
  void Fs(float* To, int32 N) { if (P + N * 4 > End) { Bad = true; return; } FMemory::Memcpy(To, P, N * 4); P += N * 4; }
};
void FQuadBuf::Init(int32 Q) { Cap = Q; P.SetNumZeroed(Q * 4); N.Init(FVector(0, 0, 1), Q * 4); for (auto& u : U) u.SetNumZeroed(Q * 4); C.Init(FLinearColor(0, 0, 0, 0), Q * 4); }

AMirrorMode::AMirrorMode() { DefaultPawnClass = AMirrorPawn::StaticClass(); }
AMirrorPawn::AMirrorPawn() {
  PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PrePhysics; AutoPossessPlayer = EAutoReceiveInput::Player0; bUseControllerRotationYaw = false;
  RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); Cam = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye")); Cam->SetupAttachment(RootComponent); Cam->bUsePawnControlRotation = false; Cam->SetConstraintAspectRatio(false);
  auto Fx = [&](const TCHAR* N, USceneComponent* To, bool World) { auto* c = CreateDefaultSubobject<UProceduralMeshComponent>(N); c->SetupAttachment(To); if (World) c->SetUsingAbsoluteLocation(true), c->SetUsingAbsoluteRotation(true); c->SetCollisionEnabled(ECollisionEnabled::NoCollision); c->SetCastShadow(false); c->bUseAsyncCooking = false; c->SetBoundsScale(1000); return c; };
  FxAdd = Fx(TEXT("FxAdd"), RootComponent, true); FxSoft = Fx(TEXT("FxSoft"), RootComponent, true); FxViewAdd = Fx(TEXT("FxViewAdd"), Cam, false); FxViewSoft = Fx(TEXT("FxViewSoft"), Cam, false); FxSoft->SetTranslucentSortPriority(1); FxAdd->SetTranslucentSortPriority(2); FxViewSoft->SetTranslucentSortPriority(3); FxViewAdd->SetTranslucentSortPriority(4);
  for (int i = 0; i < 4; i++) { auto* l = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Flash%d"), i)); l->SetupAttachment(RootComponent); l->SetUsingAbsoluteLocation(true); l->SetMobility(EComponentMobility::Movable); l->SetIntensityUnits(ELightUnits::Candelas); l->SetSourceRadius(12); l->SetVisibility(false); Flash.Add(l); }
  // a breath of light that only what is in the hands receives, so the gun keeps its shape in the dark
  Fill = CreateDefaultSubobject<UPointLightComponent>(TEXT("Fill")); Fill->SetupAttachment(Cam); Fill->SetRelativeLocation(FVector(-10, -45, 55)); Fill->SetIntensityUnits(ELightUnits::Candelas); Fill->SetIntensity(.12f); Fill->SetLightColor(FLinearColor(.72f, .84f, 1)); Fill->SetAttenuationRadius(260); Fill->SetSourceRadius(20); Fill->SetCastShadows(false); Fill->SetLightingChannels(false, true, false); Fill->VolumetricScatteringIntensity = 0; Fill->bAffectTranslucentLighting = false; Fill->bAffectGlobalIllumination = false; Fill->bAffectReflection = false;
}
void AMirrorPawn::BeginPlay() {
  Super::BeginPlay(); if (auto* PC = Cast<APlayerController>(GetController())) { PC->SetViewTarget(this); PC->DisableInput(PC); }
  auto Mat = [&](const TCHAR* N) { auto* m = LoadObject<UMaterialInterface>(nullptr, *FString::Printf(TEXT("/Game/Street/Dyn/%s.%s"), N, N)); if (!m) UE_LOG(LogTemp, Error, TEXT("MIRROR missing material %s"), N); return m; };
  struct S { UProceduralMeshComponent* M; FQuadBuf* B; int32 N; const TCHAR* T; }; for (const S& s : { S{ FxAdd, &Add, 1300, TEXT("M_FxAdd") }, S{ FxSoft, &Soft, 1400, TEXT("M_FxSoft") }, S{ FxViewAdd, &VAdd, 8, TEXT("M_FxAdd") }, S{ FxViewSoft, &VSoft, 72, TEXT("M_FxSoft") } }) {
    s.B->Init(s.N); TArray<int32> I; I.Reserve(s.N * 6); for (int32 q = 0; q < s.N; q++) for (int32 k : { 0, 1, 2, 0, 2, 3 }) I.Add(q * 4 + k); s.M->CreateMeshSection_LinearColor(0, s.B->P, I, s.B->N, s.B->U[0], s.B->U[1], s.B->U[2], s.B->U[3], s.B->C, TArray<FProcMeshTangent>(), false, false); if (auto* m = Mat(s.T)) s.M->SetMaterial(0, m); }
  if (auto* H = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/Street/Dyn/hand.hand"))) for (int i = 0; i < 4; i++) { /* two for the gun, two for carrying somebody */ auto* c = NewObject<UPoseableMeshComponent>(this); c->SetupAttachment(Cam); c->SetSkinnedAssetAndUpdate(H); c->SetBoundsScale(50); c->FirstPersonPrimitiveType = EFirstPersonPrimitiveType::FirstPerson; c->SetLightingChannels(true, true, false); c->SetVisibility(false); c->RegisterComponent(); Hand.Add(c); } else UE_LOG(LogTemp, Error, TEXT("MIRROR no hands"));
  if (auto* Sp = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"))) if (auto* m = Mat(TEXT("M_Pulse"))) for (int i = 0; i < 2; i++) { auto* c = NewObject<UStaticMeshComponent>(this); c->SetupAttachment(RootComponent); c->SetUsingAbsoluteLocation(true); c->SetStaticMesh(Sp); auto* d = UMaterialInstanceDynamic::Create(m, this); c->SetMaterial(0, d); c->SetCastShadow(false); c->SetCollisionEnabled(ECollisionEnabled::NoCollision); c->SetVisibility(false); c->RegisterComponent(); Shell.Add(c); ShellMid.Add(d); }
  auto* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); auto A = SS->CreateInternetAddr(); int32 Port = 7777; FParse::Value(FCommandLine::Get(), TEXT("MirrorPort="), Port); A->SetLoopbackAddress(); A->SetPort(Port); Listen = SS->CreateSocket(NAME_Stream, TEXT("mirror"), A->GetProtocolType()); Listen->SetReuseAddr(!PLATFORM_WINDOWS); /* on Windows this would let another program share the port */ Listen->SetNonBlocking(true); const bool Ok = Listen->Bind(*A) && Listen->Listen(1); UE_LOG(LogTemp, Display, TEXT("MIRROR LISTEN %d"), Ok ? 1 : 0);
}
void AMirrorPawn::EndPlay(const EEndPlayReason::Type R) { auto* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); if (Peer) { Peer->Close(); SS->DestroySocket(Peer); Peer = nullptr; } if (Listen) { Listen->Close(); SS->DestroySocket(Listen); Listen = nullptr; } delete Flood; Flood = nullptr; Super::EndPlay(R); }

UStaticMesh* AMirrorPawn::Find(const FString& K) { if (auto** f = Meshes.Find(K)) return *f; auto* m = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/Street/Dyn/%s.%s"), *K, *K), nullptr, LOAD_Quiet | LOAD_NoWarn); Meshes.Add(K, m); if (m) Keep.Add(m); return m; }
UStaticMeshComponent* AMirrorPawn::Spawn(const FString& K, bool View) {
  auto* m = Find(K); if (!m) return nullptr; auto* c = NewObject<UStaticMeshComponent>(this); c->SetMobility(EComponentMobility::Movable); c->SetupAttachment(View ? (USceneComponent*)Cam : RootComponent.Get()); if (!View) { c->SetUsingAbsoluteLocation(true); c->SetUsingAbsoluteRotation(true); c->SetUsingAbsoluteScale(true); }
  c->SetStaticMesh(m); c->SetCollisionEnabled(ECollisionEnabled::NoCollision); c->SetGenerateOverlapEvents(false); if (View) { c->FirstPersonPrimitiveType = EFirstPersonPrimitiveType::FirstPerson; c->SetBoundsScale(4); } c->SetVisibility(false); c->RegisterComponent(); Keep.Add(c); return c;
}
void AMirrorPawn::Clear() {
  for (auto& i : Items) { if (i.Mesh) i.Mesh->DestroyComponent(); if (i.Inst) i.Inst->DestroyComponent(); } for (auto& b : Bodies) for (auto& p : b->Part) for (auto* c : p) if (c) c->DestroyComponent();
  for (auto& b : Bends) for (auto* c : b->Lod) if (c) c->DestroyComponent(); Bends.Reset(); StateName.Reset(); if (Torch) Torch->SetVisibility(false); Tor[3] = 0; TorNew = false; ExpTo = ExpAt = 0; if (Cam) Cam->PostProcessSettings.bOverride_AutoExposureBias = false;
  for (auto& l : Lamp) if (l.C) { l.C->SetIntensity(l.I0); } Items.Reset(); Bodies.Reset(); Lamp.Reset(); Keep.Reset(); Meshes.Reset(); for (auto& p : Pool) { p.V.Reset(); p.Floats = 0; } Quads.Reset(); QuadKind.Reset(); Have = false; if (Flood) Flood->Clear();
}
void AMirrorPawn::Names(const FString& Json) {
  TSharedPtr<FJsonObject> J; if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), J) || !J) { UE_LOG(LogTemp, Error, TEXT("MIRROR bad names")); return; }
  int32 Miss = 0; FBody* Last = nullptr; for (auto& v : J->GetArrayField(TEXT("keys"))) {
    auto a = v->AsArray(); FMirrorItem I; const FString k = a[0]->AsString(); I.Key = a[1]->AsString(); I.View = a[2]->AsString() == TEXT("view");
    if (k == TEXT("m")) { I.Kind = 0; I.Mesh = Spawn(I.Key, I.View); if (I.Mesh && I.View) I.Mesh->SetLightingChannels(true, true, false); if (!I.Mesh) { Miss++; UE_LOG(LogTemp, Warning, TEXT("MIRROR missing %s"), *I.Key); } if (I.Mesh && (I.Key.Contains(TEXT("beam")) || I.Key.Contains(TEXT("glow")) || I.Key.Contains(TEXT("light")) || I.Key.Contains(TEXT("lens")))) I.Mesh->SetCastShadow(false); }
    else if (k == TEXT("i")) { I.Kind = 2; if (auto* m = Find(I.Key)) { auto* c = NewObject<UInstancedStaticMeshComponent>(this); c->SetMobility(EComponentMobility::Movable); c->SetupAttachment(RootComponent); c->SetUsingAbsoluteLocation(true); c->SetUsingAbsoluteRotation(true); c->SetStaticMesh(m); c->SetCollisionEnabled(ECollisionEnabled::NoCollision); if (I.Key.Contains(TEXT("hole"))) c->SetCastShadow(false); c->RegisterComponent(); I.Inst = c; Keep.Add(c); } else Miss++; }
    else if (k == TEXT("p")) { I.Kind = 3; I.View = a[2]->AsString().EndsWith(TEXT("v")); SpawnBend(I, FMath::Clamp(FCString::Atoi(*a[2]->AsString()), 1, 8)); if (!I.Bend->Lod[0]) { Miss++; UE_LOG(LogTemp, Warning, TEXT("MIRROR missing %s_l0"), *I.Key); } }
    else { I.Kind = 1; I.Part = I.Key.EndsWith(TEXT("_glow")) ? 1 : I.Key.EndsWith(TEXT("_heat")) ? 2 : 0; if (!I.Part) { Bodies.Add(MakeUnique<FBody>()); Last = Bodies.Last().Get(); } I.Body = Last; bool Any = false;
      for (int32 b = 0; b < 48; b++) { auto* c = Spawn(FString::Printf(TEXT("%s_b%d"), *I.Key, b), false); I.Body->Part[I.Part].Add(c); if (!c) continue; Any = true; if (I.Part) { c->SetCastShadow(false); auto*& M = I.Body->Mid[I.Part]; if (!M) { M = UMaterialInstanceDynamic::Create(c->GetMaterial(0), this); Keep.Add(M); } c->SetMaterial(0, M); } } if (!Any) { Miss++; UE_LOG(LogTemp, Warning, TEXT("MIRROR missing %s"), *I.Key); } if (!I.Part) I.Body->Gone.Init(1, 48); }
    Items.Add(MoveTemp(I)); }
  const TArray<TSharedPtr<FJsonValue>>* St = nullptr; if (J->TryGetArrayField(TEXT("state"), St)) for (auto& v : *St) StateName.Add(v->AsArray()[0]->AsString()); // only the chapters that have any
  if (StateName.Num() && !Coll) { Coll = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Street/Dyn/MPC_State.MPC_State")); if (!Coll) UE_LOG(LogTemp, Error, TEXT("MIRROR no MPC_State")); }
  TMap<FString, ULightComponent*> By; for (TActorIterator<ALight> L(GetWorld()); L; ++L) for (const FName& T : L->Tags) { FString s = T.ToString(); if (s.RemoveFromStart(TEXT("lamp:"))) By.Add(s, L->GetLightComponent()); }
  int32 Lit = 0; for (auto& v : J->GetArrayField(TEXT("lamps"))) { FLamp l; if (auto** c = By.Find(v->AsString())) { l.C = *c; l.I0 = l.C->Intensity; l.D0 = l.C->GetForwardVector(); Lit++; } Lamp.Add(l); }
  UE_LOG(LogTemp, Display, TEXT("MIRROR NAMES %d items, %d missing, %d of %d lamps, %d hands"), Items.Num(), Miss, Lit, Lamp.Num(), Hand.Num());
}

// ---- what bends. The joints of these meshes all lie at the origin, unturned (prep_dyn.py), so where a joint is now is exactly what the game sends
void AMirrorPawn::SpawnBend(FMirrorItem& I, int32 Lods) {
  Bends.Add(MakeUnique<FBend>()); FBend& B = *Bends.Last(); I.Bend = &B; B.View = I.View; B.J.Init(FTransform::Identity, 256); const bool Person = I.Key.StartsWith(TEXT("folk"));
  for (int32 l = 0; l < Lods; l++) {
    const FString N = FString::Printf(TEXT("%s_l%d"), *I.Key, l); auto* M = LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Street/Dyn/%s.%s"), *N, *N), nullptr, LOAD_Quiet | LOAD_NoWarn); B.Map.AddDefaulted(); if (!M) { B.Lod.Add(nullptr); continue; }
    auto* c = NewObject<UPoseableMeshComponent>(this); c->SetMobility(EComponentMobility::Movable); c->SetupAttachment(B.View ? (USceneComponent*)Cam : RootComponent.Get()); if (B.View) { c->FirstPersonPrimitiveType = EFirstPersonPrimitiveType::FirstPerson; c->SetLightingChannels(true, true, false); } else { c->SetUsingAbsoluteLocation(true); c->SetUsingAbsoluteRotation(true); c->SetUsingAbsoluteScale(true); } c->SetSkinnedAssetAndUpdate(M); c->SetBoundsScale(Person ? 2 : 8); c->SetCollisionEnabled(ECollisionEnabled::NoCollision); c->SetGenerateOverlapEvents(false); c->SetVisibility(false); c->RegisterComponent(); Keep.Add(c); Keep.Add(M); B.Lod.Add(c);
    const auto& Ref = M->GetRefSkeleton(); for (int32 b = 0; b < Ref.GetNum(); b++) { FString S = Ref.GetBoneName(b).ToString(); B.Map.Last().Add(S.RemoveFromStart(TEXT("j")) && S.IsNumeric() ? FCString::Atoi(*S) : -1); }
  }
}
void AMirrorPawn::Pose(FBend& B) {
  for (int32 l = 0; l < B.Lod.Num(); l++) { auto* c = B.Lod[l]; if (!c) continue; const bool On = l == B.Shown; if (c->GetVisibleFlag() != On) c->SetVisibility(On); if (!On) continue;
    if (B.View) c->SetRelativeTransform(B.Root * FTransform(FRotator(0, 90, 0))); /* the eye looks along the game's -z, the camera along its own x */ else c->SetWorldTransform(B.Root); auto& T = c->BoneSpaceTransforms; const auto& Map = B.Map[l]; for (int32 b = 0; b < T.Num() && b < Map.Num(); b++) T[b] = B.J.IsValidIndex(Map[b]) ? B.J[Map[b]] : FTransform::Identity; c->MarkRefreshTransformDirty(); }
}
// ---- numbers with a name: every one is a vector of the material collection. Three of them are also the torch in his hand
void AMirrorPawn::State(int32 i, const float* V, int32 N) {
  if (!StateName.IsValidIndex(i)) return; const FString& S = StateName[i]; if (S == TEXT("torch") && N == 4) { FMemory::Memcpy(Tor, V, 16); TorNew = true; } else if (S == TEXT("beam") && N == 3) { FMemory::Memcpy(Beam, V, 12); TorNew = true; } else if (S == TEXT("torchC") && N == 4) { FMemory::Memcpy(TorC, V, 16); TorNew = true; } else if (S == TEXT("exp") && N == 1) ExpTo = V[0];
  auto* C2 = Coll ? GetWorld()->GetParameterCollectionInstance(Coll) : nullptr; if (!C2) return;
  for (int32 k = 0; k < N; k += 4) { FLinearColor c(0, 0, 0, 0); for (int32 j = 0; j < 4 && k + j < N; j++) c.Component(j) = V[k + j]; const FString Nm = N > 4 ? S + FString::FromInt(k / 4) : S; if (!C2->SetVectorParameterValue(FName(*Nm), c)) { static TSet<FString> Said; bool Had = false; Said.Add(Nm, &Had); if (!Had) UE_LOG(LogTemp, Warning, TEXT("MIRROR no parameter %s"), *Nm); } }
}
void AMirrorPawn::Lantern() {
  if (!TorNew) return; TorNew = false; const bool On = Tor[3] > .5f; if (!Torch) { if (!On) return;
    Torch = NewObject<USpotLightComponent>(this); Torch->SetMobility(EComponentMobility::Movable); Torch->SetupAttachment(RootComponent); Torch->SetUsingAbsoluteLocation(true); Torch->SetUsingAbsoluteRotation(true); Torch->SetIntensityUnits(ELightUnits::Candelas); Torch->SetInnerConeAngle(50); Torch->SetOuterConeAngle(52); /* the shape inside the cone is the material's: hot middle, ring, spill */ Torch->SetAttenuationRadius(4600); Torch->SetSourceRadius(2.2f); Torch->SetCastShadows(true); Torch->VolumetricScatteringIntensity = 1; Torch->SetLightingChannels(true, true, false);
    if (auto* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Street/Dyn/M_Torch.M_Torch"))) Torch->SetLightFunctionMaterial(M); else { Torch->SetInnerConeAngle(6); Torch->SetOuterConeAngle(24); UE_LOG(LogTemp, Warning, TEXT("MIRROR no M_Torch: a plain cone")); } Torch->RegisterComponent(); Keep.Add(Torch); }
  if (Torch->GetVisibleFlag() != On) Torch->SetVisibility(On); if (!On) return; const FVector D = WD(V3(Beam[0], Beam[1], Beam[2])).GetSafeNormal(); if (D.IsZero()) return;
  static float Gain = -1; if (Gain < 0) { Gain = 4; FParse::Value(FCommandLine::Get(), TEXT("TorchGain="), Gain); } // the lamps of the level burn at four times the game's number too (build_ue.py)
  Torch->SetWorldLocationAndRotation(W(V3(Tor[0], Tor[1], Tor[2])), D.Rotation()); Torch->SetIntensity(Tor[3] * Gain); Torch->SetLightColor(FLinearColor(TorC[0], TorC[1], TorC[2]), false);
}

void AMirrorPawn::Net() {
  auto* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); bool Wait = false; if (Listen && Listen->HasPendingConnection(Wait) && Wait) { if (Peer) { Peer->Close(); SS->DestroySocket(Peer); } Peer = Listen->Accept(TEXT("game")); In.Reset(); At = 0; if (Peer) { Peer->SetNonBlocking(true); Peer->SetNoDelay(true); int32 Got = 0; Peer->SetReceiveBufferSize(4 << 20, Got); UE_LOG(LogTemp, Display, TEXT("MIRROR GAME CONNECTED")); } }
  static const bool Lock = FCString::Strifind(FCommandLine::Get(), TEXT("MercerShell=")) != nullptr; if (Lock && Peer) Peer->Wait(ESocketWaitConditions::WaitForRead, FTimespan::FromMilliseconds(25)); // on one computer the page sets the pace: a frame begins the moment its state arrives, so none is drawn twice or late
  if (!Peer) return; for (;;) { uint32 Pend = 0; if (!Peer->HasPendingData(Pend) || !Pend) break; const int32 O = In.Num(); In.AddUninitialized(Pend); int32 R = 0; if (!Peer->Recv(In.GetData() + O, Pend, R) || R <= 0) { In.SetNum(O); break; } In.SetNum(O + R); }
  while (In.Num() - At >= 4) { uint32 N; FMemory::Memcpy(&N, In.GetData() + At, 4); if (N > (16u << 20)) { UE_LOG(LogTemp, Error, TEXT("MIRROR lost its place")); In.Reset(); At = 0; Peer->Close(); SS->DestroySocket(Peer); Peer = nullptr; return; } if (In.Num() - At - 4 < (int32)N) break; if (!Message(In.GetData() + At + 4, N)) UE_LOG(LogTemp, Warning, TEXT("MIRROR short message")); At += 4 + N; }
  if (At == In.Num()) { In.Reset(); At = 0; } else if (At > (1 << 20)) { In.RemoveAt(0, At); At = 0; }
}
void AMirrorPawn::Note(const FString& S) { if (!Peer) return; FTCHARToUTF8 U(*(S + TEXT("\n"))); int32 Sent = 0; Peer->Send((const uint8*)U.Get(), U.Length(), Sent); }

bool AMirrorPawn::Message(const uint8* B, int32 Len) {
  FRead H{ B, B + Len }; if (H.Get<uint32>() != 0x31584d41) return false; Seq = H.Get<uint32>();
  while (H.P < H.End && !H.Bad) {
    const uint8 K = H.U1(); const uint32 N = H.Get<uint32>(); if (H.P + N > H.End) return false; FRead R{ H.P, H.P + N }; H.P += N;
    switch (K) {
    case 15: Clear(); break;
    case 1: Names(FString(FUTF8ToTCHAR((const ANSICHAR*)R.P, N))); break;
    case 2: R.Fs(C, 26); Have = true; break;
    case 3: for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 i = R.U2(); const uint8 On = R.U1(); float m[12]; if (On) R.Fs(m, 12); if (!Items.IsValidIndex(i) || !Items[i].Mesh) continue; auto* c = Items[i].Mesh; if (On) { const FTransform T = Matrix(m, Items[i].View); Items[i].View ? c->SetRelativeTransform(T) : c->SetWorldTransform(T); } if (On && Items[i].View && Items[i].Key.EndsWith(TEXT("_lens"))) { auto& I = Items[i]; if (!I.Mid) I.Mid = c->CreateDynamicMaterialInstance(0); if (I.Mid) for (int k = 0; k < 3; k++) { const V3 x = V3(m[k], m[4 + k], m[8 + k]).GetSafeNormal(); I.Mid->SetVectorParameterValue(k == 0 ? TEXT("AxX") : k == 1 ? TEXT("AxY") : TEXT("AxZ"), FLinearColor(x.X, x.Y, x.Z, 0)); } } if (c->GetVisibleFlag() != (On != 0)) c->SetVisibility(On != 0); } break;
    case 4: for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 i = R.U2(); const uint8 On = R.U1(); FBody* Y = Items.IsValidIndex(i) ? Items[i].Body : nullptr;
        if (!On) { if (Y) { for (auto& p : Y->Part) for (auto* c : p) if (c) c->SetVisibility(false); Y->Gone.Init(1, 48); } continue; }
        V3 Root; Root.X = R.F(); Root.Y = R.F(); Root.Z = R.F(); const float S = R.F(); if (Y && !Y->Mid[0]) { /* shell keeps its own material */ }
        struct FB { V3 P; FQuat Q; bool On = false; }; static TMap<FBody*, TArray<FB>> Last; auto& L = Last.FindOrAdd(Y); if (L.Num() < 48) L.SetNum(48);
        for (int32 c = R.U1(); c > 0; c--) { const int32 b = R.U1(); int16 v[7]; for (auto& x : v) x = R.S2(); if (b >= 48) continue; L[b].On = v[3] || v[4] || v[5] || v[6]; if (L[b].On) { L[b].P = V3(v[0], v[1], v[2]) / 2000.f; L[b].Q = FQuat(-v[3], -v[5], -v[4], v[6]).GetNormalized(); } }
        if (Y) for (int32 b = 0; b < 48; b++) { const FTransform T(L[b].Q, W(Root + L[b].P * S), FVector(S)); for (auto& p : Y->Part) if (p.IsValidIndex(b) && p[b]) { if (L[b].On) p[b]->SetWorldTransform(T); if ((Y->Gone[b] != 0) == (L[b].On != 0)) p[b]->SetVisibility(L[b].On); } Y->Gone[b] = !L[b].On; } } break;
    case 5: { const int32 n = R.U2(); HandM.SetNum(n); for (auto& h : HandM) { h.SetNum(12 * 17); R.Fs(h.GetData(), 12 * 17); } HandNew = true; } break;
    case 6: { TSet<UInstancedStaticMeshComponent*> Did; for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 s = R.U2(), i = R.U2(); float m[12]; R.Fs(m, 12); auto* c = Items.IsValidIndex(s) ? Items[s].Inst : nullptr; if (!c) continue; FTransform T = Matrix(m, false); if (T.GetScale3D().IsNearlyZero(1e-6)) T = FTransform(FQuat::Identity, FVector(0, 0, -90000), FVector(.0001)); while (c->GetInstanceCount() <= i) c->AddInstance(FTransform(FQuat::Identity, FVector(0, 0, -90000), FVector(.0001)), true); c->UpdateInstanceTransform(i, T, true, false, true); Did.Add(c); } for (auto* c : Did) c->MarkRenderStateDirty(); } break;
    case 7: for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 q = R.U1(), i = R.U2(), c = R.U1(); float v[24]; if (q > 7 || c > 24) return false; R.Fs(v, c); auto& P = Pool[q]; P.Floats = c; if (P.V.Num() < (i + 1) * c) P.V.SetNumZeroed((i + 1) * c); FMemory::Memcpy(P.V.GetData() + i * c, v, c * 4); } break;
    case 8: for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 i = R.U1(); const float k = R.F(); V3 d; d.X = R.F(); d.Y = R.F(); d.Z = R.F(); if (!Lamp.IsValidIndex(i) || !Lamp[i].C) continue; auto& l = Lamp[i]; const FVector D = WD(d).GetSafeNormal(); if (!l.Sent.IsZero() && !l.Sent.Equals(D, 1e-5)) l.Sweeps = true; l.Sent = D; l.C->SetIntensity(l.I0 * k); if (l.Sweeps) l.C->SetWorldRotation((FVector::DotProduct(D, l.D0) < 0 ? -D : D).Rotation()); } break;
    case 9: { const int32 n = R.U2(); for (int32 i = 0; i < FMath::Max(n, 4); i++) { if (i >= n) { Flash[i]->SetVisibility(false); continue; } V3 p; p.X = R.F(); p.Y = R.F(); p.Z = R.F(); FLinearColor c; c.R = R.F(); c.G = R.F(); c.B = R.F(); c.A = 1; const float r = R.F(), m = FMath::Max3(c.R, c.G, c.B); if (i > 3) continue; auto* l = Flash[i].Get(); l->SetWorldLocation(W(p)); l->SetLightColor(c / FMath::Max(m, 1e-4f), false); l->SetIntensity(m * .1f); l->SetAttenuationRadius(r * 100); l->SetVisibility(true); } } break;
    case 10: for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 i = R.U2(); FLinearColor c; c.R = R.F(); c.G = R.F(); c.B = R.F(); c.A = R.F(); if (!Items.IsValidIndex(i)) continue; auto& I = Items[i]; if (I.Body && I.Part) { if (I.Body->Mid[I.Part]) I.Body->Mid[I.Part]->SetVectorParameterValue(TEXT("Tint"), c); } else if (I.Mesh) { if (!I.Mid) { I.Mid = I.Mesh->CreateDynamicMaterialInstance(0); } if (I.Mid) I.Mid->SetVectorParameterValue(TEXT("Tint"), c); } } break;
    case 11: { const int32 n = R.U2(); QuadKind.Reset(); Quads.Reset(); for (int32 i = 0; i < n; i++) { QuadKind.Add(R.U1()); const int32 o = Quads.AddUninitialized(20); R.Fs(Quads.GetData() + o, 20); } } break;
    case 12: R.Fs(Air, 61); break;
    case 13: { const uint8 g = R.U1(); const FString Want = g ? TEXT("v_bk_screen") : TEXT("v_vk_screen"); TArray64<uint8> Png; Png.Append(R.P, N - 1); if (UTexture2D* T = FImageUtils::ImportBufferAsTexture2D(Png)) { T->SRGB = true; for (auto& I : Items) if (I.Mesh && I.Key == Want) { if (!I.Mid) I.Mid = I.Mesh->CreateDynamicMaterialInstance(0); if (I.Mid) I.Mid->SetTextureParameterValue(TEXT("Base"), T); } } } break;
    case 14: for (int i = 0; i < 2; i++) { float v[6]; R.Fs(v, 6); if (!Shell.IsValidIndex(i)) continue; const bool On = v[3] > 0; Shell[i]->SetVisibility(On); if (!On) continue; Shell[i]->SetWorldLocation(W(V3(v[0], v[1], v[2]))); Shell[i]->SetWorldScale3D(FVector(v[3] * 2)); ShellMid[i]->SetScalarParameterValue(TEXT("K"), v[4]); ShellMid[i]->SetScalarParameterValue(TEXT("Seed"), v[5]); } break;
    case 17: for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 i = R.U2(), Lod = int32(R.U1()) - 1; FBend* Y = Items.IsValidIndex(i) ? Items[i].Bend : nullptr; if (Lod < 0) { if (Y) { Y->Shown = -1; Pose(*Y); } continue; }
        auto Turn = [&]() { int16 v[4]; for (auto& x : v) x = R.S2(); return (v[0] | v[1] | v[2] | v[3]) ? TOptional<FQuat>(FQuat(-v[0], -v[2], -v[1], v[3]).GetNormalized()) : TOptional<FQuat>(); };
        V3 P; P.X = R.F(); P.Y = R.F(); P.Z = R.F(); const auto Q = Turn(); if (Y) { Y->Root = FTransform(Q.Get(FQuat::Identity), W(P)); Y->Shown = Y->Lod.IsValidIndex(Lod) && Y->Lod[Lod] ? Lod : 0; }
        for (int32 c = R.U1(); c > 0 && !R.Bad; c--) { const int32 j = R.U1(); V3 p; p.X = R.S2(); p.Y = R.S2(); p.Z = R.S2(); const auto q = Turn(); if (Y) Y->J[j] = q ? FTransform(*q, W(p / 2000.f)) : FTransform(FQuat::Identity, FVector::ZeroVector, FVector(1e-4)); /* put away */ } if (Y) Pose(*Y); } break;
    case 19: { TSet<UInstancedStaticMeshComponent*> Did; for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 s = R.U2(), i = R.U2(); float v[4]; R.Fs(v, 4); auto* c = Items.IsValidIndex(s) ? Items[s].Inst : nullptr; if (R.Bad || !c || i >= c->GetInstanceCount()) continue; if (c->NumCustomDataFloats != 4) c->SetNumCustomDataFloats(4); c->SetCustomData(i, MakeArrayView(v, 4), false); Did.Add(c); } for (auto* c : Did) c->MarkRenderStateDirty(); } break; // after the places (6), which make the instances
    case 18: for (int32 n = R.U2(); n > 0 && !R.Bad; n--) { const int32 i = R.U1(), c = R.U1(); float v[256]; R.Fs(v, c); if (!R.Bad) State(i, v, c); } break;
    case 16: if (GEngine) { const FString Cmd = FString(FUTF8ToTCHAR((const ANSICHAR*)R.P, N)).Left(N); UE_LOG(LogTemp, Display, TEXT("MIRROR CON %s"), *Cmd); float V; if (FParse::Value(*Cmd, TEXT("fill="), V)) Fill->SetIntensity(V); else GEngine->Exec(GetWorld(), *Cmd); } break; // only from the machine itself: see server.mjs
    case 20: case 21: case 22: case 23: if (!Flood) Flood = new FFloodDraw(this); if (!Flood->Take(K, R.P, N)) return false; break;
    default: UE_LOG(LogTemp, Warning, TEXT("MIRROR block %d"), K);
    }
    if (R.Bad) return false;
  }
  if (QuadKind.Num()) {} return !H.Bad;
}

// ---- effects: the sums the game does in its vertex shaders, done here once a frame for the few that are alive
static FORCEINLINE float Hsh(float n) { const float x = FMath::Sin(n * 78.233f + 3.1f) * 43758.5453f; return x - FMath::FloorToFloat(x); }
static FORCEINLINE float Step(float a, float b, float x) { const float t = FMath::Clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3 - 2 * t); }
struct FEye { V3 O, R, U, F; float Dep(const V3& p) const { return (p - O).Dot(F); } FVector2f Scr(const V3& p) const { const V3 d = p - O; const float z = FMath::Max(d.Dot(F), .02f); return FVector2f(d.Dot(R) / z, d.Dot(U) / z); } };
static const float CX[4] = { -1, 1, 1, -1 }, CY[4] = { -1, -1, 1, 1 };
struct FQ { V3 P[4]; float A[6] = { 0 }; int32 Id = 0; float G = 0, B = 0, Al = 1; float Dep = 0; };
static void Put(FQuadBuf& B, const FQ& q, bool View, const float* UV = nullptr, const float* Along = nullptr) {
  if (B.Used >= B.Cap) return; const int32 o = B.Used++ * 4; for (int k = 0; k < 4; k++) { B.P[o + k] = View ? E(q.P[k]) : W(q.P[k]); B.U[0][o + k] = UV ? FVector2D(UV[k * 2], UV[k * 2 + 1]) : FVector2D(CX[k], CY[k]); B.U[1][o + k] = FVector2D(Along ? Along[k] : q.A[0], q.A[1]); B.U[2][o + k] = FVector2D(q.A[2], q.A[3]); B.U[3][o + k] = FVector2D(q.A[4], q.A[5]); B.C[o + k] = FLinearColor((q.Id + .5f) / 16.f, q.G, q.B, q.Al); }
}
static void Flush(UProceduralMeshComponent* M, FQuadBuf& B) {
  if (!B.Used && !B.Was) { if (M->GetVisibleFlag()) M->SetVisibility(false); return; } if (!M->GetVisibleFlag()) M->SetVisibility(true); for (int32 i = B.Used * 4; i < B.Was * 4; i++) B.P[i] = FVector::ZeroVector; B.Was = B.Used;
  M->UpdateMeshSection_LinearColor(0, B.P, B.N, B.U[0], B.U[1], B.U[2], B.U[3], B.C, TArray<FProcMeshTangent>(), false);
}
void AMirrorPawn::Effects() {
  const float T = C[11]; FEye Y; Y.O = V3(C[0], C[1], C[2]); Y.F = V3(C[3], C[4], C[5]); Y.U = V3(C[6], C[7], C[8]); Y.R = Y.F.Cross(Y.U); FEye Z; Z.O = V3(0, 0, 0); Z.F = V3(0, 0, -1); Z.U = V3(0, 1, 0); Z.R = V3(1, 0, 0);
  Add.Used = Soft.Used = VAdd.Used = VSoft.Used = 0; TArray<FQ> S; S.Reserve(1024);
  auto Bill = [](const FEye& e, FQ& q, const V3& c, float w, float h, float an) { const float ca = FMath::Cos(an), sa = FMath::Sin(an); for (int k = 0; k < 4; k++) { const float x = CX[k] * w, y = CY[k] * h; q.P[k] = c + e.R * (ca * x - sa * y) + e.U * (sa * x + ca * y); } };
  auto Line = [&](FQ& q, const V3& a, const V3& b, float wa, float wb, bool Caps) { FVector2f d = Y.Scr(a) - Y.Scr(b); const float l = d.Size(); d = l > 1e-7f ? d / l : FVector2f(0, 1); const V3 s = Y.R * -d.Y + Y.U * d.X, t = Y.R * d.X + Y.U * d.Y; for (int k = 0; k < 4; k++) { const bool Up = CY[k] > 0; const float w = Up ? wa : wb; q.P[k] = (Up ? a : b) + s * (CX[k] * w) + (Caps ? t * (CY[k] * w) : V3(0, 0, 0)); } };
  auto Each = [&](int32 p, int32 Want, TFunctionRef<void(const float*)> Fn) { auto& P = Pool[p]; if (P.Floats != Want) return; for (int32 i = 0; i + P.Floats <= P.V.Num(); i += P.Floats) Fn(P.V.GetData() + i); };
  Each(0, 16, [&](const float* v) { const float t = T - v[8], k = t / v[9]; if (v[9] <= 0 || k < 0 || k > 1) return; const V3 P0(v[0], v[1], v[2]), V0(v[4], v[5], v[6]); const float D = v[15];
    auto at = [&](float u) { V3 p = P0 + V0 * ((1 - FMath::Exp(-D * u)) / D); p.Y -= v[7] * .5f * u * u; if (p.Y < v[3]) { const float q = v[3] - p.Y; p.Y = v[3] + q * .42f * FMath::Exp(-q * 1.4f); } return p; };
    const V3 a = at(t), b = at(FMath::Max(0.f, t - v[11])); const float da = Y.Dep(a); if (da < .05f) return; const float w = FMath::Max(v[10], da * .0011f), f = (1 - k) * (1 - k), m = (f + .15f * (1 - k)) * (.65f + .35f * FMath::Sin(T * 90 + v[8] * 700)) * FMath::Min(1.f, v[10] / w + .25f); FQ q; Line(q, a, b, w, w, true); q.A[0] = v[12] * m; q.A[1] = v[13] * m; q.A[2] = v[14] * m; q.Id = 0; Put(Add, q, false); });
  for (int32 Which : { 1, 6 }) Each(Which, 20, [&](const float* v) { const float t = T - v[8], k = t / v[9]; if (v[9] <= 0 || k < 0 || k > 1) return; const bool View = Which == 6; const FEye& e = View ? Z : Y; const float D = v[19]; V3 p = V3(v[0], v[1], v[2]) + V3(v[4], v[5], v[6]) * ((1 - FMath::Exp(-D * t)) / D); p.Y -= v[7] * .5f * t * t; bool Land = false; if (p.Y < v[3] && v[7] > 1) { p.Y = v[3]; Land = true; }
    const float s = FMath::Lerp(v[10], v[11], 1 - (1 - k) * (1 - k)), an = v[17] * 6.28f + v[18] * t * (Land ? 0 : 1); float h = 1; if (v[16] > .5f) h *= .55f; if (v[16] > 1.5f) h *= .25f + FMath::Abs(FMath::Cos(an * 1.7f + v[17] * 9)) * 1.5f; FQ q; Bill(e, q, p, s, s * h, an); q.A[0] = v[12]; q.A[1] = v[13]; q.A[2] = v[14]; q.A[3] = k; q.A[4] = v[17]; q.Al = FMath::Clamp(v[15], 0.f, 1.f); q.Id = v[16] > .5f ? 1 : 0; q.Dep = e.Dep(p); if (q.Dep < .02f) return; if (View) Put(VSoft, q, true); else S.Add(q); });
  Each(2, 12, [&](const float* v) { if (v[3] <= 0) return; const V3 A(v[0], v[1], v[2]); V3 d = V3(v[4], v[5], v[6]) - A; const float L = d.Size(), h = (T - v[3]) * v[7] + v[11] * .35f, t0 = FMath::Max(h - v[11], 0.f), t1 = FMath::Min(h, L); if (L < .01f || t0 >= L || h < 0) return; d /= L; V3 a = A + d * t1, b = A + d * t0; const float da = Y.Dep(a), db = Y.Dep(b); if (da < .06f) return; if (db < .06f) b = FMath::Lerp(a, b, FMath::Clamp((da - .06f) / FMath::Max(da - db, 1e-5f), 0.f, 1.f)); FQ q; Line(q, a, b, FMath::Max(.011f, Y.Dep(a) * .0013f), FMath::Max(.011f, Y.Dep(b) * .0013f), false); q.A[0] = v[8]; q.A[1] = v[9]; q.A[2] = v[10]; q.Id = 1; Put(Add, q, false); });
  Each(3, 8, [&](const float* v) { const float k = (T - v[4]) / v[5]; if (v[5] <= 0 || k < 0 || k > 1) return; V3 p(v[0], v[1], v[2]); p += (Y.O - p).GetSafeNormal() * .15f; FQ q; Bill(Y, q, p, v[3], v[3], 0); q.A[0] = k; q.A[1] = v[6]; q.A[2] = v[7]; q.A[3] = 1; q.Id = 2; Put(Add, q, false); });
  Each(4, 16, [&](const float* v) { const float k = (T - v[8]) / v[9]; if (v[9] <= 0 || k < 0 || k > 1) return; const V3 n(v[4], v[5], v[6]), u = (FMath::Abs(n.Y) > .9f ? n.Cross(V3(1, 0, 0)) : n.Cross(V3(0, 1, 0))).GetSafeNormal(), w = n.Cross(u), p(v[0], v[1], v[2]); FQ q; for (int j = 0; j < 4; j++) q.P[j] = p + n * .012f + (u * CX[j] + w * CY[j]) * v[3]; q.A[0] = v[12]; q.A[1] = v[13]; q.A[2] = v[14]; q.A[3] = k; q.A[4] = v[10]; q.A[5] = v[11]; q.Id = 3; Put(Add, q, false); });
  Each(5, 12, [&](const float* v) { const float k = (T - v[4]) / v[5]; if (v[5] <= 0 || k < 0 || k > 1) return; V3 p(v[0], v[1], v[2]); const float d = Y.Dep(p); if (d < .03f) return; p += (Y.O - p).GetSafeNormal() * FMath::Min(FMath::Max(v[6], v[3] * .7f), d * .5f); const float s = FMath::Max(v[3], Y.Dep(p) * .004f); FQ q; Bill(Y, q, p, s, s, 0); q.A[0] = v[8]; q.A[1] = v[9]; q.A[2] = v[10]; q.A[3] = v[11]; q.A[4] = k; q.Id = 4; Put(Add, q, false); });
  Each(7, 12, [&](const float* v) { const float k = (T - v[3]) / v[7]; if (v[3] <= 0 || k < 0 || k > 1) return; const V3 a(v[0], v[1], v[2]), b(v[4], v[5], v[6]); if (Y.Dep(a) < .06f || Y.Dep(b) < .06f) return; const float m = (1 - k * k) * (.6f + .4f * FMath::Sin(T * 170)); FQ q; Line(q, a, b, FMath::Max(v[11], Y.Dep(a) * .0045f), FMath::Max(v[11], Y.Dep(b) * .0045f), false); q.A[0] = v[8] * m; q.A[1] = v[9] * m; q.A[2] = v[10] * m; q.Id = 5; Put(Add, q, false); });
  // at the muzzle
  for (int32 i = 0; i < QuadKind.Num(); i++) { const float* v = Quads.GetData() + i * 20; FQ q; for (int k = 0; k < 4; k++) q.P[k] = V3(v[k * 3], v[k * 3 + 1], v[k * 3 + 2]); const float* x = v + 12; if (QuadKind[i] == 2) { const float UV[8] = { -1, x[0], 1, x[0], 1, x[1], -1, x[1] }; const float Al[4] = { x[2], x[2], x[3], x[3] }; q.A[1] = x[4]; q.A[2] = x[5]; q.A[3] = x[6]; q.Id = 2; Put(VSoft, q, true, UV, Al); } else { q.A[0] = x[0]; q.A[1] = x[1]; q.A[2] = x[2]; q.Id = QuadKind[i] ? 6 : 2; Put(VAdd, q, true); } }
  // the air: fires, their smoke and embers, ash and dust
  const float *A = Air, uA = A[0], uD = A[1]; const V3 uC(A[2], A[3], A[4]); const float* F = A + 5;
  for (int32 f = 0; f < 8; f++) { const float* s = F + f * 4; if (s[3] <= .01f) continue; const V3 c(s[0], s[1], s[2]); const float r = s[3]; V3 to = c - Y.O; const float dist = to.Size(); to.Y = 0; to = to.GetSafeNormal(); const V3 side(-to.Z, 0, to.X), up(0, 1, 0); const float seed = Hsh(s[0] * 3.7f + s[2] * 1.3f), near = FMath::Clamp(dist * .5f - .4f, 0.f, 1.f);
    for (int32 j = 0; j < 3; j++) { const float g = Hsh(seed * 50 + j), w = r * (j ? 1.15f : 1.7f), h = w * 3.f; const V3 b = c + side * ((j ? (j == 1 ? -1.f : 1.f) * (.75f + .3f * g) : 0) * r) + to * (j ? .35f * r * (g - .5f) : 0.f) - up * (.045f * h); FQ q; for (int k = 0; k < 4; k++) q.P[k] = b + side * (CX[k] * w * (j == 2 ? -1 : 1)) + up * ((CY[k] * .5f + .5f) * h); q.A[0] = FMath::Fmod(T * (.85f + .25f * g) + g * 40, 64.f / 30); q.A[1] = near * (j ? .8f : 1.f); q.A[2] = seed; q.Id = 8; Put(Add, q, false); }
    for (int32 j = 0; j < 2; j++) { const float g = Hsh(seed * 90 + j), w = r * (j ? 3.6f : 2.9f), h = w * 3.47f; const V3 lean = V3(.12f, 0, .05f) * h, b = c + up * (r * .5f - h * .045f) + to * (.4f * r + j * .8f); FQ q; for (int k = 0; k < 4; k++) q.P[k] = b + side * (CX[k] * w * (j ? -1 : 1)) + up * ((CY[k] * .5f + .5f) * h) + (CY[k] > 0 ? lean : V3(0, 0, 0)); q.A[0] = FMath::Fmod(T * .55f + g * 60, 64.f / 30); q.A[1] = FMath::Clamp(dist * .35f - .6f, 0.f, 1.f) * (j ? .7f : 1.f); q.A[2] = seed; q.A[3] = r; q.Id = 4; q.Dep = Y.Dep(b); if (q.Dep > -4) S.Add(q); }
    for (int32 j = 0; j < 20; j++) { const float sd = f + j * 8 + .5f, TT = 1.6f + 2.6f * Hsh(sd), a = T / TT + Hsh(sd + 3), k = FMath::Frac(a), ci = FMath::FloorToFloat(a), z = k * TT; V3 p = c + V3(Hsh(sd + ci) - .5f, .2f, Hsh(sd + ci + 5) - .5f) * r; p.Y += z * (1.2f + 1.3f * Hsh(sd + ci + 2)); p.X += z * .45f + .28f * FMath::Sin(z * 3.1f + sd * 3) * z * .6f; p.Z += .28f * FMath::Cos(z * 2.7f + sd * 5) * z * .6f; const float d = Y.Dep(p); if (d < .1f) continue; FQ q; const float w = FMath::Max(.007f + .008f * Hsh(sd + 6), d * .0011f); Bill(Y, q, p, w, w, 0); q.A[0] = (1 - k) * (.5f + .5f * FMath::Sin(T * (9 + 14 * Hsh(sd)) + sd)) * Step(0, .05f, k); q.Id = 7; Put(Add, q, false); } }
  if (uA > .001f) { const float B = FMath::Lerp(15.f, 14.f, uD); const V3 half(B * .5f); const float *uS = A + 37, *uE = A + 49; auto Mod = [](float x, float y) { return x - y * FMath::FloorToFloat(x / y); };
    for (int32 i = 0; i < 680; i++) { const float s = i + .5f, z = Hsh(s + 8); const V3 v = FMath::Lerp(V3(.55f, -.42f - .35f * z, .16f), V3(.05f, -.035f, .03f), uD); V3 b = V3(Hsh(s), Hsh(s + 1.7f), Hsh(s + 5.3f)) * B + v * T; b += V3(FMath::Sin(T * (.5f + z) + s), .4f * FMath::Sin(T * .7f + s * 2), FMath::Cos(T * (.6f + z) + s * 3)) * FMath::Lerp(.34f, .10f, uD); const V3 e = b - Y.O + half; const V3 rel = V3(Mod(e.X, B), Mod(e.Y, B), Mod(e.Z, B)) - half, p = rel + Y.O; const float D = Y.Dep(p); if (p.Y < .015f || D < .12f) continue;
      const float ember = Hsh(s + 12) > .86f ? 1 - uD : 0; float lit = 0; for (int j = 0; j < 3; j++) { const float *a = uS + j * 4, *g = uE + j * 4; if (g[3] <= 0) continue; const V3 q0(a[0], a[1], a[2]), d = V3(g[0], g[1], g[2]) - q0; const float k = FMath::Clamp((p - q0).Dot(d) / d.Dot(d), 0.f, 1.f), q = (p - q0 - d * k).Size(), w = .25f + a[3] * k; lit += FMath::Exp(-q * q / (w * w)) * g[3]; }
      const float r = FMath::Lerp(.009f + .017f * z * z, .0030f + .0032f * z, uD), w = FMath::Max(r, D * FMath::Lerp(.0014f, .0024f, uD)), an = T * (z - .5f) * 4 + s, sy = FMath::Lerp(.35f + .65f * FMath::Abs(FMath::Sin(T * (1 + 2 * z) + s)), 1.f, FMath::Max(uD, ember)); FQ q; Bill(Y, q, p, w, w * sy, an);
      q.A[0] = uA * Step(.4f, 1.8f, D) * Step(B * .5f, B * .4f, rel.Size()) * FMath::Min(1.f, r * r / (w * w) * 1.6f + .25f); q.A[1] = ember * (.55f + .45f * FMath::Sin(T * (5 + 7 * z) + s)); q.A[2] = lit; q.A[3] = uD; q.A[4] = uC.X; q.A[5] = uC.Y; q.B = FMath::Clamp(uC.Z, 0.f, 1.f); q.Id = 3; q.Dep = D; S.Add(q); } }
  S.Sort([](const FQ& a, const FQ& b) { return a.Dep > b.Dep; }); for (auto& q : S) Put(Soft, q, false);
  Flush(FxAdd, Add); Flush(FxSoft, Soft); Flush(FxViewAdd, VAdd); Flush(FxViewSoft, VSoft);
}
void AMirrorPawn::Tick(float Dt) {
  Super::Tick(Dt); GlassTick(); Net(); Frames++; Worst = FMath::Max(Worst, Dt); const double Now = FPlatformTime::Seconds(); if (Now - Noted > 1) { Note(FString::Printf(TEXT("{\"seq\":%u,\"fps\":%.1f,\"worst\":%.1f}"), Seq, Frames / (Now - Noted), Worst * 1000)); Noted = Now; Frames = 0; Worst = 0; } if (!Have) return;
  const FVector F = WD(V3(C[3], C[4], C[5])), U = WD(V3(C[6], C[7], C[8])); SetActorLocationAndRotation(W(V3(C[0], C[1], C[2])), FRotationMatrix::MakeFromXZ(F, U).ToQuat());
  FVector2D V(1920, 1080); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->GetViewportSize(V); const float As = V.Y > 0 ? V.X / V.Y : 1.7778f; auto Wide = [&](float v) { return FMath::RadiansToDegrees(2 * FMath::Atan(FMath::Tan(FMath::DegreesToRadians(v) * .5f) * As)); }; Cam->SetFieldOfView(Wide(C[9])); Cam->SetEnableFirstPersonFieldOfView(true); Cam->SetFirstPersonFieldOfView(Wide(C[10])); { const float t = FMath::Tan(FMath::DegreesToRadians(C[10]) * .5f); for (auto& I : Items) if (I.Mid && I.Key.EndsWith(TEXT("_lens"))) I.Mid->SetVectorParameterValue(TEXT("Tan"), FLinearColor(t * As, t, 0, 0)); }
  // the Hesitation: cold and still, the red of the machines the one colour left
  Hes = FMath::FInterpTo(Hes, C[13], Dt, C[13] > 0 ? 24 : 5); auto& P = Cam->PostProcessSettings; const bool On = Hes > .004f; P.bOverride_ColorSaturation = P.bOverride_ColorGain = P.bOverride_VignetteIntensity = On; if (On) { P.ColorSaturation = FVector4(1 - .62f * Hes, 1 - .72f * Hes, 1 - .6f * Hes, 1); P.ColorGain = FVector4(FMath::Lerp(1.f, .74f, Hes), FMath::Lerp(1.f, .98f, Hes), FMath::Lerp(1.f, 1.28f, Hes), 1); P.VignetteIntensity = FMath::Lerp(.3f, .95f, Hes); }
  if (HandNew) { HandNew = false; const FTransform Mir(FQuat::Identity, FVector::ZeroVector, FVector(1, 1, 1)); for (int32 h = 0; h < HandM.Num() && h < Hand.Num(); h++) { auto* c = Hand[h].Get(); if (!c->GetVisibleFlag()) c->SetVisibility(true); auto& B = c->BoneSpaceTransforms; const auto& Ref = c->GetSkinnedAsset()->GetRefSkeleton(); 
      const FTransform T0 = Matrix(HandM[h].GetData(), true); const bool Neg = T0.GetDeterminant() < 0; const FVector Sc = Neg ? FVector(1, -1, 1) : FVector::OneVector; if (!c->GetRelativeScale3D().Equals(Sc)) c->SetRelativeScale3D(Sc);
      for (int32 b = 0; b < B.Num(); b++) { FString N = Ref.GetBoneName(b).ToString(); int32 J = -1; if (N.RemoveFromStart(TEXT("j"))) J = FCString::Atoi(*N); if (J < 0 || J > 16) { B[b] = FTransform::Identity; continue; } float m[12]; FMemory::Memcpy(m, HandM[h].GetData() + J * 12, 48); if (Neg) for (int k = 0; k < 4; k++) m[k] = -m[k]; /* the mirrored side: eye y is the game's x, undone again by the component's scale */ B[b] = Matrix(m, true); }
      c->MarkRefreshTransformDirty(); } }
  if (ExpTo > 0) { static float Bias = -99; if (Bias < -98) { Bias = .45f; FParse::Value(FCommandLine::Get(), TEXT("ExpAdd="), Bias); } // the eye: slow to get used to the dark, quicker to the light (metro.js: adapt)
    ExpAt = ExpAt <= 0 ? ExpTo : ExpAt + (ExpTo - ExpAt) * (1 - FMath::Exp(-(ExpTo > ExpAt ? .9f : 1.9f) * Dt)); Cam->PostProcessSettings.bOverride_AutoExposureBias = true; Cam->PostProcessSettings.AutoExposureBias = FMath::Log2(ExpAt) + Bias; }
  Lantern(); Effects(); if (Flood) Flood->Draw(C);
}
