// The window rules of GlassWin.inl tried on three real windows (under Wine or Windows): glass.exe picture HWND = the picture; glass.exe = the test
#include <windows.h>
#include <stdio.h>
#include "../unreal/GlassWin.inl"
static LRESULT CALLBACK P(HWND h, UINT m, WPARAM w, LPARAM l) { return DefWindowProcA(h, m, w, l); }
static HWND mk(const char *t, int x, int y, int w, int h) { WNDCLASSA c = { 0 }; c.lpfnWndProc = P; c.lpszClassName = "g"; c.hInstance = GetModuleHandle(0); RegisterClassA(&c); HWND r = CreateWindowExA(0, "g", t, WS_POPUP, x, y, w, h, 0, 0, c.hInstance, 0); ShowWindow(r, SW_SHOW); return r; }
static void pump(int ms) { DWORD t = GetTickCount(); MSG m; while (GetTickCount() - t < (DWORD)ms) { while (PeekMessageA(&m, 0, 0, 0, PM_REMOVE)) DispatchMessageA(&m); Sleep(5); } }
static HWND nextv(HWND h) { do h = GetWindow(h, GW_HWNDNEXT); while (h && !IsWindowVisible(h)); return h; }
static int bad; static void ok(const char *n, int v) { printf("%s %s\n", v ? "ok  " : "FAIL", n); if (!v) bad++; fflush(stdout); }
int main(int c, char **v) {
  if (c > 2) { HWND g = (HWND)(UINT_PTR)_strtoui64(v[2], 0, 10); mk("picture", 0, 0, 640, 360); SetForegroundWindow(FindWindowA(0, "picture")); for (;;) { pump(50); if (!GlassStep(g)) return 7; } }
  int W = GetSystemMetrics(0), H = GetSystemMetrics(1); HWND g = mk("glass", 0, 0, W, H); SetWindowPos(g, HWND_TOPMOST, 0, 0, 0, 0, 3); SetForegroundWindow(g); char l[600], me[300]; GetModuleFileNameA(0, me, 300); sprintf(l, "\"%s\" picture %llu", me, (unsigned long long)(UINT_PTR)g); STARTUPINFOA s = { sizeof s }; PROCESS_INFORMATION p; CreateProcessA(0, l, 0, 0, 0, 0, 0, 0, &s, &p); pump(2500);
  HWND q = FindWindowA(0, "picture"); RECT r; GetWindowRect(q, &r); ok("the picture fills the screen", r.right - r.left == W && r.bottom - r.top == H); ok("directly under the glass", nextv(g) == q); ok("the glass has the keyboard", GetForegroundWindow() == g); ok("no button on the taskbar, never woken", (GetWindowLongPtrA(q, GWL_EXSTYLE) & (WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW)) == (WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW));
  HWND o = mk("other", 50, 50, 300, 200); SetForegroundWindow(o); ShowWindow(g, SW_MINIMIZE); pump(500); ok("away with the glass", !IsWindowVisible(q)); ok("the other program is left alone", IsWindowVisible(o)); ShowWindow(g, SW_RESTORE); SetWindowPos(g, HWND_TOPMOST, 0, 0, 0, 0, 3); SetForegroundWindow(g); pump(500); ok("back with the glass", IsWindowVisible(q)); ok("again directly under it, above the other program", nextv(g) == q);
  SetWindowPos(o, HWND_TOPMOST, 0, 0, 0, 0, 3 | SWP_NOACTIVATE); SetWindowPos(o, g, 0, 0, 0, 0, 3 | SWP_NOACTIVATE); pump(500); ok("something slipped in between is put behind", nextv(g) == q);
  DestroyWindow(g); ok("ends when the app is gone", WaitForSingleObject(p.hProcess, 3000) == 0); DWORD e; GetExitCodeProcess(p.hProcess, &e); ok("by itself", e == 7); if (e == STILL_ACTIVE) TerminateProcess(p.hProcess, 1); return bad; }
