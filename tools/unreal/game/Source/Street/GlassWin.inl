// Plain Windows calls only, so it can be tried without Unreal (test/glass.c). Keeps the picture window directly under the glass window of the app: same screen, never taking the keyboard, away when the glass is away.
// returns 0 when the app is gone, 1 when the picture is seen, 2 when it is put away
static BOOL CALLBACK GlassPick(HWND H, LPARAM P) { RECT R, B; HWND* Best = (HWND*)P; if (GetWindow(H, GW_OWNER) || !GetWindowRect(H, &R)) return TRUE; if (*Best && GetWindowRect(*Best, &B) && (B.right - B.left) * (B.bottom - B.top) >= (R.right - R.left) * (R.bottom - R.top)) return TRUE; *Best = H; return TRUE; }
static int GlassStep(HWND Glass) {
  static HWND Own = NULL; const UINT Quiet = SWP_NOACTIVATE | SWP_NOMOVE | SWP_NOSIZE; HWND N; RECT R; MONITORINFO M;
  if (!IsWindow(Glass)) return 0;
  if (!Own || !IsWindow(Own)) { Own = NULL; EnumThreadWindows(GetCurrentThreadId(), GlassPick, (LPARAM)&Own); if (!Own) return 1; ShowWindow(Own, SW_HIDE); SetWindowLongPtrW(Own, GWL_EXSTYLE, (GetWindowLongPtrW(Own, GWL_EXSTYLE) | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW) & ~WS_EX_APPWINDOW); } // no button of its own on the taskbar, and a click can never wake it
  if (IsIconic(Glass)) { if (IsWindowVisible(Own)) ShowWindow(Own, SW_HIDE); return 2; }
  if (!IsWindowVisible(Glass)) return 1;
  if (!IsWindowVisible(Own)) ShowWindow(Own, SW_SHOWNOACTIVATE);
  if (GetForegroundWindow() == Own) SetForegroundWindow(Glass); // the window that has the keyboard may hand it on: this is the only moment Windows allows it
  M.cbSize = sizeof(M); if (GetMonitorInfoW(MonitorFromWindow(Glass, MONITOR_DEFAULTTOPRIMARY), &M) && GetWindowRect(Own, &R) && !EqualRect(&R, &M.rcMonitor)) SetWindowPos(Own, NULL, M.rcMonitor.left, M.rcMonitor.top, M.rcMonitor.right - M.rcMonitor.left, M.rcMonitor.bottom - M.rcMonitor.top, SWP_NOACTIVATE | SWP_NOZORDER);
  for (N = GetWindow(Glass, GW_HWNDNEXT); N && N != Own && !IsWindowVisible(N); N = GetWindow(N, GW_HWNDNEXT)) { }
  if (N != Own) { if ((GetWindowLongPtrW(Glass, GWL_EXSTYLE) & WS_EX_TOPMOST) && !(GetWindowLongPtrW(Own, GWL_EXSTYLE) & WS_EX_TOPMOST)) SetWindowPos(Own, HWND_TOPMOST, 0, 0, 0, 0, Quiet); SetWindowPos(Own, Glass, 0, 0, 0, 0, Quiet); }
  return 1;
}
