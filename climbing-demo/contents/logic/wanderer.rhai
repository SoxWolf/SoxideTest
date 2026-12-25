// A gecko that goes from place to place in the ruin, over whatever lies in
// between, and rests there. The way is found by the engine (`nav_agent_3d`).

// How long it rests at most, seconds.
export let rest = 3.0;

let trip = #{ count: 0, wait: 0.0 };

// The same for the same numbers: every run looks alike.
fn chance(n) {
    let x = sin(to_float(me() % 1000) * 12.9898 + to_float(n) * 78.233) * 43758.5453;
    x - x.floor()
}

fn between(n, low, high) { low + (high - low) * chance!(n) }

fn start() {
    add_tag(me(), "Gecko");
    trip.wait = chance!(0);
}

// The cloister runs from x = -8.5 to 5.1, its front at z = 0.3, its back wall
// at z = -3.9, the vault 3 to 4.8 m high, the terrace at 5.4 m.
fn travel() {
    trip.count += 1;
    let n = trip.count * 7;
    let x = between!(n, -8.0, 4.6);
    let place = chance!(n + 1);
    if place < 0.32 { nav3d_goal_pos(me(), x, 4.6, between!(n + 2, -3.0, -1.2)); return; }
    if place < 0.55 { nav3d_goal_pos(me(), x, between!(n + 2, 3.2, 5.0), 0.4); return; }
    if place < 0.65 { nav3d_goal_pos(me(), x, between!(n + 2, 0.6, 2.8), -3.8); return; }
    if place < 0.74 { nav3d_goal_pos(me(), x, 5.5, between!(n + 2, -3.8, 0.0)); return; }
    if place < 0.90 {
        // Around the tower.
        let a = between!(n + 2, -1.2, 1.6);
        nav3d_goal_pos(me(), 10.9 + sin(a) * 1.8, between!(n + 3, 1.0, 6.6), -2.1 + cos(a) * 1.8);
        return;
    }
    nav3d_goal_pos(me(), x, 0.1, between!(n + 2, 0.8, 4.0));
}

fn update(dt) {
    if trip.wait > 0.0 {
        trip.wait -= dt;
        if trip.wait <= 0.0 { travel!(); }
        return;
    }
    if nav3d_failed(me()) { travel!(); return; }
    if nav3d_arrived(me()) { trip.wait = 0.1 + rest * chance!(trip.count * 7 + 5); }
}
