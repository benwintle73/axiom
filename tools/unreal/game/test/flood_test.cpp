// g++ -std=c++20 -O2 flood_test.cpp && ./a.out steps.bin heights.bin : steps the waves with the drops a real run of the web game sent, and compares the water with what the graphics card had at the end (tools/unreal/ch2_link.mjs writes both)
#include "../Source/Street/Flood.h"
#include <chrono>
#include <cstdio>
#include <cstdint>
int main(int c, char** v) {
	if (c < 3) return 2;
	auto Load = [](const char* p) { std::vector<float> a; if (FILE* f = std::fopen(p, "rb")) { std::fseek(f, 0, SEEK_END); a.resize(std::ftell(f) / 4); std::rewind(f); if (std::fread(a.data(), 4, a.size(), f)) {} std::fclose(f); } return a; };
	const auto S = Load(v[1]), G = Load(v[2]); if (S.size() < 4 || G.empty()) return 2; axiom::Waves W; size_t p = 0; const int n = int(S[p++]); const float size = S[p++], k = S[p++]; W.Init(n, size, k); int steps = 0, drops = 0; const auto t0 = std::chrono::steady_clock::now();
	while (p < S.size()) { const float x = S[p++], z = S[p++]; const int d = int(S[p++]); W.Step(x, z, &S[p], d); p += d * 4; steps++; drops += d; }
	const double ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t0).count() / steps; double worst = 0, sum = 0, big = 0, dot = 0, a2 = 0, b2 = 0; for (size_t i = 0; i < G.size(); i++) { const double e = std::fabs(G[i] - W.H[i]); worst = std::max(worst, e); sum += e * e; big = std::max(big, double(std::fabs(G[i]))); dot += G[i] * W.H[i]; a2 += G[i] * G[i]; b2 += W.H[i] * W.H[i]; }
	float h, gx, gz; W.Sample(W.X, W.Z, h, gx, gz);
	std::printf("%d steps, %d drops, %.3f ms a step. highest wave %.2f mm, worst difference %.3f mm, rms %.4f mm, alike %.5f\n", steps, drops, ms, big * 1e3, worst * 1e3, std::sqrt(sum / G.size()) * 1e3, dot / std::sqrt(a2 * b2 + 1e-30)); return G.size() == W.H.size() && worst < 1e-3 && big > 2e-3 ? 0 : 1;
}
