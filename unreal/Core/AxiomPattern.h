// AXIOM: the machine that remembers a route. Plain C++17 with no engine types, so it can be tested
// anywhere and called from an Unreal component. Distances in metres, time in seconds.
//
// The rule a player can learn:
//   Seen on the same route twice running -> the machine grows suspicious (head turns, lamp narrows, tone).
//   That warning always lasts TellTime -> then it guards that route and is half blind to the other.
//   Seen on the other route, or not seen on the guarded one for ForgetTime -> it goes back to scanning.
#pragma once
#include <cstdint>

namespace axiom {

enum class Route : uint8_t { None, Arcade, Underpass };
enum class Mood : uint8_t { Scanning, Suspicious, Guarding };
enum class Cue : uint8_t { None, HeadTurn, Guard, Release };   // one shot, for animation, light and sound

struct PatternTuning {
    int   Repeats = 2;        // sightings of one route in a row before it reacts
    float SightingGap = 2.5f; // staying in view counts once in this time
    float TellTime = 1.5f;    // warning before it commits; never skipped
    float ForgetTime = 14.f;  // guarding with nothing to see
    float ScanRange = 16.f, GuardRange = 26.f, BlindRange = 7.f;
    float GuardFocus = 1.7f;  // how much faster it notices you on the route it guards
    float NoticeTime = 1.6f;  // seconds in full view, close up, before it fires
};

struct PatternState {         // copy this whole struct into a checkpoint
    Mood  Now = Mood::Scanning;
    Route Habit = Route::None; // the route it has been counting
    int   Count = 0;
    float SinceSeen = 1e6f, Tell = 0.f, Quiet = 0.f, Notice = 0.f;
};

class Pattern {
public:
    PatternTuning T; PatternState S;

    float RangeOn(Route r) const {
        if (S.Now != Mood::Guarding) return T.ScanRange;
        return r == S.Habit ? T.GuardRange : T.BlindRange;
    }
    bool Alarmed() const { return S.Notice >= 1.f; }

    // Once a frame. `clear`: nothing solid between the machine's lamp and the player.
    Cue Tick(float dt, Route r, float distance, bool clear) {
        Cue cue = Cue::None;
        const float range = RangeOn(r);
        const bool seen = clear && r != Route::None && distance < range;
        S.SinceSeen += dt;

        // Notice: fills faster close up, drains in cover. This is the bar the player sees.
        if (seen) S.Notice += dt / T.NoticeTime * (1.25f - 0.75f * distance / range) * (S.Now == Mood::Guarding && r == S.Habit ? T.GuardFocus : 1.f);
        else      S.Notice -= dt * 0.5f;
        S.Notice = S.Notice < 0.f ? 0.f : S.Notice > 1.f ? 1.f : S.Notice;

        if (seen) {
            if (S.SinceSeen >= T.SightingGap || r != S.Habit) {
                if (r == S.Habit) ++S.Count;
                else { if (S.Now != Mood::Scanning) cue = Cue::Release; S.Now = Mood::Scanning; S.Habit = r; S.Count = 1; }
            }
            S.SinceSeen = 0.f;
        }
        if (S.Now == Mood::Scanning && S.Count >= T.Repeats) { S.Now = Mood::Suspicious; S.Tell = 0.f; cue = Cue::HeadTurn; }
        else if (S.Now == Mood::Suspicious && (S.Tell += dt) >= T.TellTime) { S.Now = Mood::Guarding; S.Quiet = 0.f; cue = Cue::Guard; }
        else if (S.Now == Mood::Guarding) {
            S.Quiet = seen && r == S.Habit ? 0.f : S.Quiet + dt;
            if (S.Quiet >= T.ForgetTime) { const float n = S.Notice; S = PatternState{}; S.Notice = n; cue = Cue::Release; }
        }
        return cue;
    }
};
} // namespace axiom
