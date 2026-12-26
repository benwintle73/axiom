// g++ -std=c++20 mind_test.cpp && ./a.out < events : replays the events the web game's mind was given and prints every change it makes; run.mjs compares. With no input: the new habits' own tests.
#include "../Source/Street/Mind.h"
#include <cstdio>
#include <cstring>
#include <string>
using namespace axiom;
static int Bad = 0;
#define OK(c) do { if (!(c)) { Bad++; std::printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)
int main(int c, char** v) {
	Mind M; if (c > 1) { M.T.WebOnly = true; double t = 0; char k; M.OnChange = [&](const Change& x) { std::printf("%.2f %s %d %d\n", t, Answers()[int(x.What)].Id, x.Level, x.Learned); };
		while (std::scanf(" %c", &k) == 1) { if (k == 'k') { double d; int p, b; if (std::scanf("%lf %d %d", &d, &p, &b) != 3) return 2; Kill K; K.Dist = d; K.Part = Kill::EPart(p); K.By = Kill::EBy(b); M.Killed(K); } else { double dt, s; int f, i; if (std::scanf("%lf %d %d %lf", &dt, &f, &i, &s) != 4) return 2; t += dt; M.Update(dt, {f != 0, i != 0, float(s)}); } } return 0; }
	auto Run = [&](Mind& m, double s, Moment q) { for (double t = 0; t < s; t += .05) m.Update(.05, q); };
	{ Mind m; for (int i = 0; i < 8; i++) { m.Killed({12, Kill::Leg, Kill::Gun, i % 2}); Run(m, 1, {}); } OK(m.Level(Habit::Legs) == 1); for (int i = 0; i < 30; i++) { m.Killed({12, Kill::Torso, Kill::Gun, i % 2}); Run(m, 3, {}); } OK(m.Level(Habit::Legs) == 0); }
	{ Mind m; for (int i = 0; i < 9; i++) { m.Reloaded(true); } Run(m, 1, {}); OK(m.Level(Habit::Reload) == 1); for (int i = 0; i < 20; i++) { m.Reloaded(false); Run(m, 5, {}); } OK(m.Level(Habit::Reload) == 0); }
	{ Mind m; for (int i = 0; i < 11; i++) m.Killed({12, Kill::Torso, Kill::Gun, 1}); Run(m, 1, {}); OK(m.Level(Habit::OneGun) == 0); m.Killed({12, Kill::Torso, Kill::Gun, 1}); Run(m, 1, {}); OK(m.Level(Habit::OneGun) == 1); }
	{ Mind m; Run(m, 40, {true, false, 4, true}); OK(m.Level(Habit::Retreat) >= 1); Mind n; n.Load(m.S); OK(n.Level(Habit::Retreat) == m.Level(Habit::Retreat)); }
	{ Mind m; for (int i = 0; i < 40; i++) { m.Killed({40, Kill::Head, Kill::Gun, 1, true}); m.Reloaded(true); Run(m, 10, {true, true, 0, true}); OK(int(m.S.Active.size()) <= m.T.MaxActive); } }            // never more than two at once
	{ Mind m; int n = 0; double last = -99, t = 0; m.OnChange = [&](const Change&) { OK(t - last > 9.9); last = t; n++; }; for (int i = 0; i < 6000; i++) { t += .1; if (i % 23 == 0) m.Killed({float(i % 50), Kill::EPart(i / 700 % 3), Kill::EBy(i / 900 % 3), i / 400 % 3}); m.Update(.1, {true, i / 500 % 2 == 0, float(i / 300 % 3)}); } OK(n > 3); } // changes stay apart
	std::printf(Bad ? "%d failed\n" : "mind: all good\n", Bad); return Bad != 0;
}
