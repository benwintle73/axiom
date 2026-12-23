// Build and run: unreal/Tests/run.sh
#include "../Core/AxiomPattern.h"
#include <cmath>
#include <cstdio>
#include <vector>
using namespace axiom;
static int bad = 0;
#define CHECK(c) do { if (!(c)) { ++bad; std::printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

// The street, flat: three open gaps on each route with cover between. The machine stands in the middle.
struct Run { bool caught = false; float peak = 0, time = 0; int turns = 0, guards = 0; float tell = -1; };
static Run street(const std::vector<Route>& plan, float fps, float speed = 4.5f, float wait = 3.f) {
    Pattern p; Run r; const float dt = 1.f / fps; float turnAt = 0;
    auto tick = [&](Route on, float d, bool clear) {
        Cue c = p.Tick(dt, on, d, clear); r.time += dt; r.peak = std::fmax(r.peak, p.S.Notice); r.caught |= p.Alarmed();
        if (c == Cue::HeadTurn) { ++r.turns; turnAt = r.time; } if (c == Cue::Guard) { ++r.guards; r.tell = r.time - turnAt; } };
    for (Route on : plan) {
        const float side = 11.f, half = 3.2f; // a 6.4 m gap, 11 m from the machine
        for (float z = -half; z < half && !r.caught; z += speed * dt) tick(on, std::sqrt(side * side + z * z), true);
        for (float t = 0; t < wait && !r.caught; t += dt) tick(on, side, false); // behind cover
        if (r.caught) break;
    }
    return r;
}
int main() {
    const Route A = Route::Arcade, U = Route::Underpass;
    for (float fps : {30.f, 60.f, 144.f}) {
        Run same = street({A, A, A, A}, fps), swap = street({A, A, U, U}, fps), alt = street({A, U, A, U}, fps), walk = street({A}, fps, 1.8f);
        std::printf("%3.0f fps | same route: %s after %.1f s | show then switch: %s, peak %.2f | alternate: %s, peak %.2f\n", fps,
            same.caught ? "caught" : "through", same.time, swap.caught ? "caught" : "through", swap.peak, alt.caught ? "caught" : "through", alt.peak);
        CHECK(same.caught); CHECK(same.guards == 1);
        CHECK(!swap.caught); CHECK(swap.guards >= 1);
        CHECK(!alt.caught); CHECK(alt.turns == 0);
        CHECK(walk.caught);                                      // strolling across in the open is never safe
        CHECK(same.tell >= 1.5f - 1e-3f && same.tell < 1.6f);    // the warning is always there, at any frame rate
    }
    { // guarding one route leaves the other nearly blind
        Pattern p; p.S.Now = Mood::Guarding; p.S.Habit = A; CHECK(p.RangeOn(A) > p.RangeOn(Route::None)); CHECK(p.RangeOn(U) < 11.f); }
    { // it forgets, and says so
        Pattern p; p.S.Now = Mood::Guarding; p.S.Habit = A; Cue c = Cue::None; float t = 0;
        while (c == Cue::None && t < 60) { c = p.Tick(1 / 60.f, Route::None, 99, false); t += 1 / 60.f; }
        CHECK(c == Cue::Release && std::fabs(t - 14.f) < .1f); CHECK(p.S.Now == Mood::Scanning); }
    { // a checkpoint copy plays on exactly the same
        Pattern a; for (int i = 0; i < 200; i++) a.Tick(1 / 60.f, A, 11, i % 90 < 30); Pattern b; b.S = a.S;
        for (int i = 0; i < 900; i++) CHECK(a.Tick(1 / 60.f, i < 400 ? A : U, 11, i % 200 < 40) == b.Tick(1 / 60.f, i < 400 ? A : U, 11, i % 200 < 40)); }
    std::printf(bad ? "%d FAILED\n" : "all passed\n", bad); return bad != 0;
}
