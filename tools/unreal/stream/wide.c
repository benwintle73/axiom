// the relay pins its socket buffers at 64 KB, which is 2 Mbit/s across an ocean: leave them to the system, which sizes them to the line
#define _GNU_SOURCE
#include <dlfcn.h>
#include <sys/socket.h>
int setsockopt(int s, int l, int o, const void *v, socklen_t n) {
  static int (*real)(int, int, int, const void *, socklen_t); if (!real) real = dlsym(RTLD_NEXT, "setsockopt");
  int t = 0; socklen_t z = sizeof t; if (l == SOL_SOCKET && (o == SO_SNDBUF || o == SO_RCVBUF) && !getsockopt(s, SOL_SOCKET, SO_TYPE, &t, &z) && t == SOCK_STREAM) return 0;
  return real(s, l, o, v, n);
}
