#pragma once
// AXIOM's mind, native. The same rules as src/core/learn.js in the web game (test/mind_test.cpp holds the two side by side), and more habits to see.
// No engine types and no clock of its own, so it can be tested with a plain compiler and replayed exactly.
//
// The bargain with the player, never broken:
//   every answer is announced, can be seen on the machine that carries it, and has a counter;
//   it answers HOW you win, never how well: no aim, health or damage is ever changed in secret;
//   one change at a time, and it lets go when you change.
#include <algorithm>
#include <array>
#include <cmath>
#include <functional>
#include <vector>
namespace axiom {
enum class Habit : int { Range, Heads, Explosive, Indoors, Still, Close, Hack, Legs, Reload, Slide, OneGun, Retreat, Count };
constexpr int HABITS = int(Habit::Count);
struct Answer { const char* Id; const char* Name; const char* Counter; const char* Saw; float On; bool Timed; bool Web; }; // Saw: what it says it saw, %d = the share in percent
inline const std::array<Answer, HABITS>& Answers() {
	static const std::array<Answer, HABITS> A = {{
		{"shield", "SHIELD CARRIERS", "Flank them, hit the legs, or use an EMP", "%d%% of kills from long range", .55f, false, true},
		{"plate", "HEAD PLATING", "The chest core is uncovered", "%d%% of kills to the head", .5f, false, true},
		{"spread", "DISPERSED FORMATION", "Each one is alone now", "%d%% of kills by explosion", .45f, false, true},
		{"sweep", "INTERIOR SWEEP", "Their lights give them away", "%d%% of the fight indoors", .7f, true, true},
		{"flush", "FLUSHING CHARGES", "Listen for the beep and move", "%d%% of the fight holding still", .5f, true, true},
		{"keep", "STAND-OFF RANGE", "Break their line of sight", "%d%% of kills up close", .6f, false, true},
		{"harden", "HARDENED UNITS", "An EMP strips the hardening", "%d%% of kills by intrusion", .4f, false, true},
		{"greave", "LEG GUARDS", "Guards make them slow to turn", "%d%% of hits to the legs", .5f, false, false},
		{"rush", "RELOAD RUSH", "Reload early, or let them come", "Caught reloading in the open %d%% of the time", .5f, false, false},
		{"trip", "LOW FIRE", "Jump or stand: they are aiming at the floor", "%d%% of attacks from a slide", .4f, false, false},
		{"tune", "TUNED ARMOR", "It is tuned to one gun. Use another", "%d%% of kills with one weapon", .85f, false, false},
		{"cutoff", "CUT-OFF TEAM", "They split up to get behind you. Hit the half in front", "%d%% of the fight falling back", .5f, true, false},
	}};
	return A;
}
struct Tune { float Memory = 14, TimeMemory = 75; int MinKills = 6; float MinTime = 25, Off = .7f, Step = .16f; int MaxActive = 2, MaxLevel = 3; float Gap = 20; bool WebOnly = false; };
struct Kill { float Dist = 15; enum EPart { Torso, Head, Leg } Part = Torso; enum EBy { Gun, Explosive, Hack, Melee } By = Gun; int Weapon = 0; bool Sliding = false; };
struct Moment { bool Fighting = false, Indoors = false; float Speed = 0; bool FallingBack = false; };
struct Change { Habit What; int Level; bool Learned; int Percent; };
struct Saved { int Kills = 0; double Seen = 0, Weight = 0, Fight = 0, Reloads = 0, SideL = 0, SideR = 0; std::array<double, HABITS> Sum{}; std::array<double, 4> Guns{}; std::vector<std::pair<int, int>> Active; };

class Mind {
public:
	Tune T; std::function<void(const Change&)> OnChange; Saved S; double Wait = 0;
	void Reset() { S = Saved(); Wait = 0; }
	void Load(const Saved& In) { S = In; Wait = 0; for (auto& v : S.Sum) if (!std::isfinite(v)) v = 0; S.Active.erase(std::remove_if(S.Active.begin(), S.Active.end(), [](auto& a) { return a.first < 0 || a.first >= HABITS || a.second < 1; }), S.Active.end()); }
	void Lean(double N) { const double F = 1 - std::min(1.0, std::fabs(N)) * .03; S.SideL *= F; S.SideR *= F; (N < 0 ? S.SideL : S.SideR) += std::fabs(N); }
	int Favours() const { return S.SideL + S.SideR < 2 ? 0 : S.SideL >= S.SideR ? -1 : 1; } // the side you step to when something is aimed at you
	void Killed(const Kill& K) {
		const double F = 1 - 1 / double(T.Memory); S.Kills++; S.Weight = S.Weight * F + 1; const bool Gun = K.By == Kill::Gun;
		for (auto& g : S.Guns) { g *= F; }
		if (Gun && K.Weapon >= 0 && K.Weapon < 4) S.Guns[K.Weapon] += 1;
		auto Hit = [&](Habit H, bool B) { auto& v = S.Sum[int(H)]; v = v * F + (B ? 1 : 0); };
		Hit(Habit::Range, Gun && K.Dist > 28); Hit(Habit::Heads, Gun && K.Part == Kill::Head); Hit(Habit::Explosive, K.By == Kill::Explosive); Hit(Habit::Close, K.Dist < 8 && K.By != Kill::Hack); Hit(Habit::Hack, K.By == Kill::Hack);
		Hit(Habit::Legs, Gun && K.Part == Kill::Leg); Hit(Habit::Slide, K.Sliding); S.Sum[int(Habit::OneGun)] = *std::max_element(S.Guns.begin(), S.Guns.end());
	}
	void Reloaded(bool InTheOpen) { const double F = 1 - 1 / 8.0; S.Reloads = S.Reloads * F + 1; auto& v = S.Sum[int(Habit::Reload)]; v = v * F + (InTheOpen ? 1 : 0); }
	void Update(double Dt, const Moment& M) {
		Wait = std::max(0.0, Wait - Dt);
		if (M.Fighting) { const double F = std::exp(-Dt / T.TimeMemory); S.Seen += Dt; S.Fight = S.Fight * F + Dt; auto Tick = [&](Habit H, bool B) { auto& v = S.Sum[int(H)]; v = v * F + (B ? Dt : 0); }; Tick(Habit::Indoors, M.Indoors); Tick(Habit::Still, M.Speed < .6f); Tick(Habit::Retreat, M.FallingBack); }
		if (Wait <= 0) Think();
	}
	double Share(int H) const { const double W = H == int(Habit::Reload) ? S.Reloads : Answers()[H].Timed ? S.Fight : S.Weight; return W > 0 ? S.Sum[H] / W : 0; }
	int Level(Habit H) const { for (auto& a : S.Active) if (a.first == int(H)) return a.second; return 0; }
private:
	bool Ready(int H) const { return H == int(Habit::Reload) ? S.Reloads >= 4 : Answers()[H].Timed ? S.Seen >= T.MinTime : S.Kills >= (H == int(Habit::OneGun) ? 2 * T.MinKills : T.MinKills); }
	int Want(int H) const { const double s = Share(H) - Answers()[H].On; return Ready(H) && s >= 0 ? std::min(T.MaxLevel, 1 + int(std::floor(s / (H == int(Habit::OneGun) ? .05 : T.Step) + 1e-6))) : 0; }
	void Tell(int H, int L, bool Up) { if (OnChange) OnChange({Habit(H), L, Up, int(std::lround(Share(H) * 100))}); }
	void Think() { // one change at a time, so each can be noticed: let go first, then deepen or add the strongest habit
		for (size_t i = 0; i < S.Active.size(); i++) { auto [H, N] = S.Active[i]; if (Share(H) < Answers()[H].On * T.Off) { if (N > 1) S.Active[i].second = N - 1; else S.Active.erase(S.Active.begin() + i); Wait = T.Gap / 2; Tell(H, N - 1, false); return; } }
		int Best = -1; double Bs = 0;
		for (int H = 0; H < HABITS; H++) { if (T.WebOnly && !Answers()[H].Web) continue; const int Now = Level(Habit(H)), W = Want(H); if (W <= Now || (!Now && int(S.Active.size()) >= T.MaxActive)) continue; const double s = Share(H) / Answers()[H].On; if (s > Bs) { Bs = s; Best = H; } }
		if (Best < 0) return;
		int L = 1; bool Found = false; for (auto& a : S.Active) if (a.first == Best) { L = ++a.second; Found = true; } if (!Found) S.Active.push_back({Best, 1}); Wait = T.Gap; Tell(Best, L, true);
	}
};
}
