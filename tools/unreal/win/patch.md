# Changes needed outside this folder

Nothing in `/home/user/axiom-ue` has been edited. The web game needs no change there: `tools/web.mjs` makes its edits on the copy (listed at the end). The Unreal side needs A to C before the Windows build.

## A. Unreal code: 6 edits in `tools/unreal/game/Source/Street/Mirror.cpp`, 3 new files

`python3 unreal/apply.py /home/user/axiom-ue/tools/unreal/game/Source/Street` does all of it, or stops untouched if an edit does not fit exactly once. Linux and the streamed version behave as before: everything hangs on `-MirrorPort=` and `-MercerShell=`, which only the app passes. New files to copy beside it: `unreal/Glass.h`, `unreal/Glass.cpp`, `unreal/GlassWin.inl`.

1. After `#include "Mirror.h"` add
   `#include "Glass.h"`
2. After `#include "Materials/MaterialInstanceDynamic.h"` add
   `#include "Misc/CommandLine.h"` and `#include "Misc/Parse.h"`
3. Replace `A->SetLoopbackAddress(); A->SetPort(7777);` with
   `int32 Port = 7777; FParse::Value(FCommandLine::Get(), TEXT("MirrorPort="), Port); A->SetLoopbackAddress(); A->SetPort(Port);`
4. Replace `Listen->SetReuseAddr(true);` with
   `Listen->SetReuseAddr(!PLATFORM_WINDOWS);`
5. In `AMirrorPawn::Net()`, before `if (!Peer) return; for (;;) { uint32 Pend = 0;` add
   `static const bool Lock = FCString::Strifind(FCommandLine::Get(), TEXT("MercerShell=")) != nullptr; if (Lock && Peer) Peer->Wait(ESocketWaitConditions::WaitForRead, FTimespan::FromMilliseconds(25));`
6. In `AMirrorPawn::Tick`, replace `Super::Tick(Dt); Net();` with `Super::Tick(Dt); GlassTick(); Net();`

Why: 5 starts each Unreal frame the moment the page's state arrives (up to one frame less delay, no doubled frames). `GlassTick` keeps Unreal's window directly under the app's, hands the keyboard back, hides and stops drawing when the player Alt+Tabs away, and ends Unreal if the app disappears. Without A the game still plays, but after Alt+Tab another program can stay visible between the two windows, and Unreal's opening window may keep the keyboard until the first click.

## B. Unreal project settings for the Windows build (`tools/unreal/play.sh setup`)

In `Street.uproject` for Windows leave out `{"Name":"PixelStreaming2","Enabled":true}`: not used, and it opens network connections.

Add to `DefaultEngine.ini`:

```
[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
!D3D12TargetedShaderFormats=ClearArray
+D3D12TargetedShaderFormats=PCD3D_SM6
[/Script/Engine.UserInterfaceSettings]
bAllowHighDPIInGameMode=True
```

and to its `[SystemSettings]`: `r.FullScreenMode=1` (borderless, never exclusive), `r.PSOPrecaching=1`.

Add to `DefaultGame.ini` under `[/Script/UnrealEd.ProjectPackagingSettings]`:

```
BuildConfiguration=PPBC_Shipping
IncludeCrashReporter=False
IncludePrerequisites=False
IncludeAppLocalPrerequisites=True
bShareMaterialShaderCode=True
```

Package with `-clientconfig=Shipping`. A Development build also works (the app finds either), but it is slower and shows developer tools.

## C. The runtime

Unreal's Windows program needs `msvcp140.dll`, `vcruntime140.dll` and `vcruntime140_1.dll`. `IncludeAppLocalPrerequisites` puts them in the folder; `pack.sh` warns if they are not there. Most gaming PCs already have them, a clean Windows does not. The app then says so in plain words instead of failing silently.

## D. For information: edits made on the packed copy of the web game (`tools/web.mjs`)

- `index.html`: the app's script and styles added; search text and manifest links removed.
- `style.css`: the Google Fonts line removed; the same Barlow fonts travel in the app.
- `src/chapters.js`: only chapter 1 remains and `LAST = 1`; the code and assets of the others are not packed.
- `src/unreal/client.js`: `new WebSocket(ws('/link'))` becomes `(window.__UE.open ? window.__UE.open() : new WebSocket(ws('/link')))`, and the text `'Connecting to the graphics computer'` becomes `window.__UE.says || 'Connecting to the graphics computer'`.
- `src/gate.js` is not touched. It lets `localhost` and `127.*` in without a code, so the app serves the page as `mercer://game/`, where it asks as the public site does.

If one of these no longer matches, the pack stops with the line that changed.

The packed web game must be the version the Unreal level was exported from: things are matched by name.

## E. Why a glass window over Unreal, and not the page inside Unreal

- Unreal can hold a web page itself (its Web Browser plugin), but it draws that page into a picture first and copies it, offers no proper mouse capture, and comes without the codecs for the film and the mp3 sound. More delay, and work with nothing to show for it.
- The glass costs something too: Windows then joins the two windows itself, so Unreal cannot send its frames straight to the screen. Expect up to one screen refresh more delay (17 ms at 60 Hz, 7 ms at 144 Hz), a little graphics time, and no G-Sync or FreeSync. Edit 5 above wins back up to a frame. Real exclusive full screen is impossible with anything on top, so Unreal runs borderless.
- If check 4 or 7 of TEST.md comes back bad on good cards, the lasting answer is to draw the display in Unreal and leave the page unseen. The app would stay as it is.
