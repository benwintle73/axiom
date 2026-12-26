// g++ -std=c++20 -O2 under_test.cpp && ./a.out frames.bin : the dust, steam and sparks a real run of chapter 3 sent (tools/unreal/ch3_link.mjs writes the file: per frame 26 numbers of the eye, then u32 length and bytes of message 26 and of message 27), run through the code that Unreal uses
#include "../Source/Street/Under.h"
#include <chrono>
#include <cstdio>
int main(int c, char** v) {
	if (c < 2) return 2; std::vector<uint8_t> B; if (FILE* f = std::fopen(v[1], "rb")) { std::fseek(f, 0, SEEK_END); B.resize(std::ftell(f)); std::rewind(f); if (std::fread(B.data(), 1, B.size(), f)) {} std::fclose(f); } if (B.empty()) return 2;
	axiom::Under W; size_t p = 0; int frames = 0, bad = 0, most = 0; long seen[6] = { 0 }; double ms = 0; float low = 9, high = -9;
	while (p + 104 <= B.size()) { float C[26]; std::memcpy(C, &B[p], 104); p += 104; for (int k = 0; k < 2; k++) { uint32_t n; std::memcpy(&n, &B[p], 4); p += 4; if (n) { if (!(k ? W.TakeDust(&B[p], n) : W.TakeSteam(&B[p], n))) bad++; if (n > 4 && (k ? W.TakeDust(&B[p], n - 1) : W.TakeSteam(&B[p], n - 1))) bad++; /* cut short it must say so */ if (!k) W.TakeSteam(&B[p], n); } p += n; }
		axiom::Under::Sight Y; Y.O = { C[0], C[1], C[2] }; Y.F = { C[3], C[4], C[5] }; Y.U = { C[6], C[7], C[8] }; Y.R = Y.F.Cross(Y.U); Y.T = C[11]; Y.Hand = Y.O + Y.F * .25f; Y.Hand.y -= .32f; const auto t = std::chrono::steady_clock::now(); W.Build(Y); ms += std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - t).count(); frames++; most = std::max(most, int(W.Cards.size()));
		for (const auto& q : W.Cards) { seen[q.Id]++; for (const auto& a : q.P) { if (!std::isfinite(a.x + a.y + a.z)) bad++; if (q.Id == axiom::Card::Grit) { low = std::min(low, a.y); high = std::max(high, a.y); } if ((a - Y.O).Len() > 90) bad++; } if (!std::isfinite(q.A[0]) || q.A[0] < 0 || q.A[0] > 3) bad++; } for (size_t i = 1; i < W.Cards.size(); i++) if (W.Cards[i - 1].Dep < W.Cards[i].Dep) bad++; }
	std::printf("UNDER %d frames, cards at most %d, %.3f ms a frame; grit %ld falls %ld rolls %ld glints %ld sparks %ld steam %ld; grit between %.2f and %.2f m; faults %d\n", frames, most, ms / frames, seen[0], seen[1], seen[2], seen[3], seen[4], seen[5], low, high, bad); for (long s : seen) if (!s) bad++; if (low < -.6f || high > 11.7f) bad++; /* the vault of the hall is 11.6 m high */ return bad ? 1 : 0;
}
