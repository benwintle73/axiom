// Chapter 3: what falls from the vault, what the turbines breathe out, and where each little card of it stands this frame. The sums of the vertex shaders in src/weapons/metrofx.js (grit, veil, glint) and src/level/metro/line/line.js (ml_steam).
// Plain C++ without the engine, so that tools/unreal/game/test/under_test.cpp can run it on what a real game sent. Metres, y up, as in the game; UnderDraw.cpp turns it over.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>
namespace axiom {
struct Vec { float x = 0, y = 0, z = 0; Vec operator+(const Vec& o) const { return { x + o.x, y + o.y, z + o.z }; } Vec operator-(const Vec& o) const { return { x - o.x, y - o.y, z - o.z }; } Vec operator*(float k) const { return { x * k, y * k, z * k }; } float Dot(const Vec& o) const { return x * o.x + y * o.y + z * o.z; } Vec Cross(const Vec& o) const { return { y * o.z - z * o.y, z * o.x - x * o.z, x * o.y - y * o.x }; } float Len() const { return std::sqrt(Dot(*this)); } Vec Unit() const { const float l = Len(); return l > 1e-9f ? *this * (1 / l) : Vec{}; } };
struct Card { enum Kind { Grit, Fall, Roll, Glint, Spark, Steam }; Vec P[4]; float U[4][2], A[4] = { 0, 0, 0, 0 }; int Id = 0; float Dep = 0; };
class Under {
public:
	static constexpr int NGrit = 1800, NVeil = 90, NGlint = 40, NSteam = 256;
	struct Sight { Vec O, F, U, R; float T = 0; Vec Hand; float Dep(const Vec& p) const { return (p - O).Dot(F); } };
	std::vector<Card> Cards; // farthest first
	void Clear() { std::fill(Pool[0].begin(), Pool[0].end(), 0.f); std::fill(Pool[1].begin(), Pool[1].end(), 0.f); std::fill(Pool[2].begin(), Pool[2].end(), 0.f); Hot.clear(); }
	Under() { Pool[0].assign(NGrit * 12, 0.f); Pool[1].assign(NVeil * 12, 0.f); Pool[2].assign(NGlint * 8, 0.f); }
	// message 27: u16 n, then u8 pool, u16 place, 12 numbers (glints 8)
	bool TakeDust(const uint8_t* b, uint32_t n) { const uint8_t* e = b + n; if (n < 2) return false; int c = U2(b); b += 2; for (; c > 0; c--) { if (b + 3 > e) return false; const int s = b[0], i = U2(b + 1); b += 3; if (s > 2) return false; const int f = s == 2 ? 8 : 12; if (b + f * 4 > e) return false; if (i < int(Pool[s].size()) / f) std::memcpy(&Pool[s][i * f], b, f * 4); b += f * 4; } return b == e; }
	// message 26: u16 n, then 8 numbers: place and size, then hot, speed or strength and turn
	bool TakeSteam(const uint8_t* b, uint32_t n) { if (n < 2) return false; const uint32_t c = U2(b); if (n != 2 + c * 32) return false; Hot.resize(std::min<uint32_t>(c, NSteam) * 8); if (!Hot.empty()) std::memcpy(Hot.data(), b + 2, Hot.size() * 4); return true; }
	void Build(const Sight& Y) {
		Cards.clear(); const float T = Y.T;
		for (int i = 0; i < NGrit; i++) { const float *a = &Pool[0][i * 12], *t = a + 4, *v = a + 8; if (t[1] <= 0) continue; const float s = T - t[0], k = s / t[1]; if (k < 0 || k > 1) continue; const float vt = std::max(v[2], .01f), q = 1 - std::exp(-s * 9.8f / vt); Vec p{ a[0], a[1] - vt * (s - q * vt / 9.8f), a[2] }; const bool Land = p.y <= a[3]; const float w = std::min(s, 1.6f);
			p.x += v[0] * w + .02f * std::sin(s * 5 + t[3] * 9); p.z += v[1] * w + .02f * std::sin(s * 4.1f + t[3] * 17); p.y = std::max(p.y, a[3]); const float D = Y.Dep(p); if (D < .15f) continue; const float r = std::max(t[2], D * .0013f), len = Land ? 0 : vt * q * .011f; Card c; Bill(Y, c, p, r, r, 0, len); c.Id = Card::Grit; c.A[0] = std::min(1.f, t[2] / r * 1.3f) * (1 - Step(.75f, 1, k)) * Step(.15f, .6f, D); c.Dep = D; Cards.push_back(c); }
		for (int i = 0; i < NVeil; i++) { const float *a = &Pool[1][i * 12], *t = a + 4, *v = a + 8; if (t[1] <= 0) continue; const float s = T - t[0], k = s / t[1]; if (k < 0 || k > 1) continue; const Vec d{ a[0] - Y.O.x, 0, a[2] - Y.O.z }, side = Vec{ -d.z, 0, d.x }.Unit(); Card c;
			if (v[2] < .5f) { const float H = a[1] - a[3], bot = std::min(H, 1.9f * s + (s <= 1.2f ? .5f * s * s : 0)), top = std::min(std::max(0.f, (s - .9f) * .62f), H * .86f); for (int j = 0; j < 4; j++) { const float y = QY[j] * .5f + .5f, w = t[2] * (.75f + 1.25f * (1 - y) * std::min(1.f, s * .7f) + s * .22f); c.P[j] = Vec{ a[0] + v[0] * s * (1.2f - y), a[1] - Mix(std::max(bot, top + .1f), top, y), a[2] + v[1] * s * (1.2f - y) } + side * (QX[j] * w); c.U[j][0] = QX[j]; c.U[j][1] = QY[j]; }
				c.Id = Card::Fall; c.Dep = Y.Dep(Vec{ a[0], (a[1] + a[3]) * .5f, a[2] }); c.A[0] = v[3] * Step(0, .05f, k) * std::pow(1 - k, 1.3f) * Step(.35f, 1.5f, c.Dep); }
			else { const float r = t[2] * (.4f + 1.5f * (1 - std::exp(-s * 1.1f))); const Vec p{ a[0] + v[0] * s, a[3] + r * .28f + .03f * s, a[2] + v[1] * s }; Bill(Y, c, p, r, r * .62f, 0, 0); c.Id = Card::Roll; c.Dep = Y.Dep(p); c.A[0] = v[3] * Step(0, .12f, k) * (1 - k) * (1 - k) * Step(.5f, 1.6f, c.Dep); }
			c.A[1] = k; c.A[2] = t[3]; if (c.A[0] > .002f && c.Dep > -2) Cards.push_back(c); }
		for (int i = 0; i < NGlint; i++) { const float *a = &Pool[2][i * 8], *t = a + 4; if (t[1] <= 0) continue; const float s = T - t[0], k = s / t[1]; if (k < 0 || k > 1) continue; const float n = t[3] * 40, e = k * k * (3 - 2 * k), g = Step(0, .3f, k); const Vec h = Vec{ a[0], a[1], a[2] } + Vec{ std::cos(n) * .22f, .35f * std::sin(std::min(1.f, k * 1.6f) * 3.1416f) + .1f, std::sin(n) * .22f } * g, p = h + (Y.Hand - h) * (e * e); const float D = Y.Dep(p); if (D < .03f) continue; const float tw = std::pow(std::fabs(std::sin(s * 13 + n)), 6.f), r = std::max(t[2], D * .003f) * (.45f + 1.5f * tw); Card c; Bill(Y, c, p, r, r, n + s * 7, 0); c.Id = Card::Glint; c.A[0] = (.35f + 2.2f * tw) * Step(0, .1f, k) * Step(1, .85f, k); c.Dep = D; Cards.push_back(c); }
		for (size_t i = 0; i + 8 <= Hot.size(); i += 8) { const float *a = &Hot[i], *b = a + 4; const Vec p{ a[0], a[1], a[2] }; const float D = Y.Dep(p); if (D < .05f) continue; Card c; c.Dep = D;
			if (b[0] > .5f) { const Vec d{ b[1], b[2], b[3] }, s = (d.Cross(Y.O - p) + Vec{ 1e-4f, 1e-4f, 1e-4f }).Unit(); for (int j = 0; j < 4; j++) { c.P[j] = p + d * (.022f * QY[j]) + s * (.006f * QX[j]); c.U[j][0] = QX[j]; c.U[j][1] = QY[j]; } c.Id = Card::Spark; c.A[0] = b[0]; }
			else { if (b[1] < .001f) continue; Bill(Y, c, p, a[3], a[3], b[3], 0); c.Id = Card::Steam; c.A[0] = b[1]; c.A[1] = b[3]; } Cards.push_back(c); }
		std::sort(Cards.begin(), Cards.end(), [](const Card& a, const Card& b) { return a.Dep > b.Dep; });
	}
private:
	static constexpr float QX[4] = { -1, 1, 1, -1 }, QY[4] = { -1, -1, 1, 1 }; std::vector<float> Pool[3], Hot;
	static int U2(const uint8_t* b) { return b[0] | b[1] << 8; } static float Mix(float a, float b, float k) { return a + (b - a) * k; }
	static float Step(float a, float b, float x) { const float t = std::clamp((x - a) / (b - a), 0.f, 1.f); return t * t * (3 - 2 * t); }
	static void Bill(const Sight& Y, Card& c, const Vec& p, float w, float h, float an, float len) { const float ca = std::cos(an), sa = std::sin(an); for (int j = 0; j < 4; j++) { const float x = QX[j] * w, y = QY[j] * (h + len); c.P[j] = p + Y.R * (ca * x - sa * y) + Y.U * (sa * x + ca * y); c.U[j][0] = QX[j]; c.U[j][1] = QY[j]; } }
};
}
