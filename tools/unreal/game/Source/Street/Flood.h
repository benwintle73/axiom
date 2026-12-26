// The waves of the flood, stepped exactly as src/render/water.js steps them on the graphics card, from the same drops. Plain C++, so that tools/unreal/game/test/flood_test.cpp can hold it against the web game.
#pragma once
#include <algorithm>
#include <cmath>
#include <vector>
namespace axiom {
struct Waves {
	int N = 0; float Size = 0, C = .075f, X = 0, Z = 0; std::vector<float> H, Was, Next, Edge; bool Any = false; // H height in metres, Was the step before; row = game z, column = game x
	void Init(int n, float size, float c) { N = n; Size = size; C = c; X = Z = 0; H.assign(n * n, 0.f); Was = Next = H; Edge.clear(); Any = false; }
	float Dx() const { return Size / N; }
	static float Smooth(float a, float b, float v) { const float t = std::clamp((v - a) / (b - a), 0.f, 1.f); return t * t * (3 - 2 * t); }
	// one sixtieth of a second. (ox, oz): the middle of the grid from now on, always whole cells from the last; drops: x, z, radius, height each
	void Step(float ox, float oz, const float* Drops, int Count) {
		const int sx = int(std::lround((ox - X) / Dx())), sz = int(std::lround((oz - Z) / Dx())); X = ox; Z = oz; Any = Any || Count > 0; if (!Any) return;
		auto At = [&](int i, int j) { return H[std::clamp(j, 0, N - 1) * N + std::clamp(i, 0, N - 1)]; };
		auto One = [&](float s, float w, float sum) { float n = 2 * s - w + (sum - 4 * s) * C; n += (sum * .25f - n) * .012f; return n * .9905f; };
		for (int j = 0; j < N; j++) { const int b = j + sz; const bool Row = b >= 1 && b < N - 1; int i = 0; float* To = &Next[j * N];
			auto Slow = [&](int End) { for (; i < End; i++) { const int a = i + sx; const bool In = a >= 0 && b >= 0 && a < N && b < N; To[i] = One(In ? H[b * N + a] : 0.f, In ? Was[b * N + a] : 0.f, At(a - 1, b) + At(a + 1, b) + At(a, b - 1) + At(a, b + 1)); } };
			if (Row) { Slow(std::clamp(1 - sx, 0, N)); const int End = std::clamp(N - 1 - sx, i, N); const float *S = &H[b * N], *W = &Was[b * N], *U = S - N, *D = S + N; for (; i < End; i++) { const int a = i + sx; To[i] = One(S[a], W[a], S[a - 1] + S[a + 1] + U[a] + D[a]); } } Slow(N); }
		for (int q = 0; q < Count; q++) { const float* D = Drops + q * 4; const float R2 = D[2] * D[2], R = D[2] * 2.4495f; // six radii squared, as there
			const int i0 = std::max(0, int((D[0] - R - X) / Dx() + N * .5f) - 1), i1 = std::min(N - 1, int((D[0] + R - X) / Dx() + N * .5f) + 1), j0 = std::max(0, int((D[1] - R - Z) / Dx() + N * .5f) - 1), j1 = std::min(N - 1, int((D[1] + R - Z) / Dx() + N * .5f) + 1);
			for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { const float x = ((i + .5f) / N - .5f) * Size + X - D[0], z = ((j + .5f) / N - .5f) * Size + Z - D[1], k = (x * x + z * z) / R2; if (k < 6) Next[j * N + i] += D[3] * (1 - k) * std::exp(-k); } }
		if (int(Edge.size()) != N) { Edge.resize(N); for (int i = 0; i < N; i++) Edge[i] = Smooth(.5f, .44f, std::fabs((i + .5f) / N - .5f)); }
		float Most = 0; for (int j = 0; j < N; j++) { const float bz = .1f * Edge[j]; float* R = &Next[j * N]; for (int i = 0; i < N; i++) { const float n = std::min(.2f, std::max(-.2f, R[i] * (.9f + Edge[i] * bz))); R[i] = n; Most = std::max(Most, std::fabs(n)); } }
		// what was `now` is `before` for the next step, moved along with the grid
		std::fill(Was.begin(), Was.end(), 0.f); const int i0 = std::clamp(-sx, 0, N), i1 = std::clamp(N - sx, i0, N); if (i1 > i0) for (int j = std::max(0, -sz); j < std::min(N, N - sz); j++) std::copy_n(&H[(j + sz) * N + i0 + sx], i1 - i0, &Was[j * N + i0]);
		H.swap(Next); if (Most < 1e-6f) { Any = false; std::fill(H.begin(), H.end(), 0.f); std::fill(Was.begin(), Was.end(), 0.f); }
	}
	// height, and the slope towards +x and +z (metres per metre), at a place in the world; nothing outside the grid
	void Sample(float x, float z, float& h, float& gx, float& gz) const {
		h = gx = gz = 0; if (!N) return; const float u = (x - X) / Dx() + N * .5f - .5f, v = (z - Z) / Dx() + N * .5f - .5f; const int i = int(std::floor(u)), j = int(std::floor(v)); if (i < 1 || j < 1 || i > N - 3 || j > N - 3) return; const float a = u - i, b = v - j;
		auto P = [&](int p, int q) { return H[q * N + p]; }; auto L = [&](float p, float q, float r, float s) { return (p + (q - p) * a) * (1 - b) + (r + (s - r) * a) * b; }; h = L(P(i, j), P(i + 1, j), P(i, j + 1), P(i + 1, j + 1)); const float k = .5f / Dx();
		auto X1 = [&](int p, int q) { return (P(p + 1, q) - P(p - 1, q)) * k; }; auto Z1 = [&](int p, int q) { return (P(p, q + 1) - P(p, q - 1)) * k; }; gx = L(X1(i, j), X1(i + 1, j), X1(i, j + 1), X1(i + 1, j + 1)); gz = L(Z1(i, j), Z1(i + 1, j), Z1(i, j + 1), Z1(i + 1, j + 1));
	}
};
} // namespace axiom
