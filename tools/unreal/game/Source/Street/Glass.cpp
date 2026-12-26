#include "Glass.h"
#include "CoreMinimal.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include <windows.h>
#include "GlassWin.inl"
#include "Windows/HideWindowsPlatformTypes.h"
void GlassTick() {
  static const uint64 Shell = [] { uint64 V = 0; FParse::Value(FCommandLine::Get(), TEXT("MercerShell="), V); return V; }(); static double Next = 0; if (!Shell) return; const double Now = FPlatformTime::Seconds(); if (Now < Next) return; Next = Now + .05;
  const int R = GlassStep((HWND)(UPTRINT)Shell); if (!R) { FPlatformMisc::RequestExit(false); return; } if (GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = R == 2; // nothing is drawn while nobody looks
}
#else
void GlassTick() { }
#endif
