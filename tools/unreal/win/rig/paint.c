// The stand-in's window: a horizon and headings that follow the camera it was sent, and what else came. gcc paint.c -lX11 -lm
#include <X11/Xlib.h>
#include <X11/Xutil.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(int c, char **v) { Display *d = XOpenDisplay(0); int s = DefaultScreen(d), W = atoi(v[1]), H = atoi(v[2]); Window w = XCreateSimpleWindow(d, RootWindow(d, s), 0, 0, W, H, 0, 0, 0x203040); XStoreName(d, w, "Street");
  Atom st = XInternAtom(d, "_NET_WM_STATE", 0), fs = XInternAtom(d, "_NET_WM_STATE_FULLSCREEN", 0); XChangeProperty(d, w, st, 4, 32, PropModeReplace, (unsigned char *)&fs, 1); XSelectInput(d, w, ButtonPressMask | KeyPressMask); XMapRaised(d, w); GC g = XCreateGC(d, w, 0, 0); Pixmap p = XCreatePixmap(d, w, W, H, DefaultDepth(d, s)); XFontStruct *f = XLoadQueryFont(d, "10x20"); if (!f) f = XLoadQueryFont(d, "fixed"); if (f) XSetFont(d, g, f->fid);
  char l[2048]; while (fgets(l, sizeof l, stdin)) { while (XPending(d)) { XEvent e; XNextEvent(d, &e); if (e.type == ButtonPress || e.type == KeyPress) { printf("INPUT REACHED THE PICTURE\n"); fflush(stdout); } }
    float yaw, pitch, fov, flash; int n = 0; sscanf(l, "%f %f %f %f %n", &yaw, &pitch, &fov, &flash, &n); float k = H / 2 / tanf(fov * .00872665f); int y = H / 2 + (int)(tanf(pitch) * k); XSetForeground(d, g, flash > 0 ? 0xb08040 : 0x2a4a6a); XFillRectangle(d, p, g, 0, 0, W, H); XSetForeground(d, g, 0x4a3a2a); if (y < H) XFillRectangle(d, p, g, 0, y < 0 ? 0 : y, W, H - (y < 0 ? 0 : y));
    for (int a = 0; a < 360; a += 15) { float r = remainderf(a * .0174533f - yaw, 6.2831853f); if (fabsf(r) > 1.3f) continue; int x = W / 2 - (int)(tanf(r) * k); char t[8]; sprintf(t, "%d", a); XSetForeground(d, g, a % 90 ? 0x7090a0 : 0xffd060); XFillRectangle(d, p, g, x - 2, y - 160, 4, 160); XDrawString(d, p, g, x - 10, y - 170, t, strlen(t)); }
    XSetForeground(d, g, 0xffffff); int yy = H / 3; char *q = l + n, *m; while (q && *q) { m = strchr(q, '|'); int L = m ? (int)(m - q) : (int)strcspn(q, "\n"); XDrawString(d, p, g, W / 2 - 330, yy, q, L); yy += 24; q = m ? m + 1 : 0; }
    XCopyArea(d, p, w, g, 0, 0, W, H, 0, 0); XFlush(d); } return 0; }
