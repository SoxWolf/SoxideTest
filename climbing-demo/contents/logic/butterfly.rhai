// Flies from place to place close to the walls, stays a moment, and is off
// when a gecko comes near.

// How near one may come, metres.
export let shy = 0.55;
// How long it stays at most, seconds.
export let stay = 4.0;

let trip = #{ count: 0, wait: 0.5 };

fn chance(n) {
    let x = sin(to_float(me() % 1000) * 12.9898 + to_float(n) * 78.233) * 43758.5453;
    x - x.floor()
}

fn between(n, low, high) { low + (high - low) * chance!(n) }

fn start() { add_tag(me(), "Butterfly"); }

fn travel() {
    trip.count += 1;
    trip.wait = stay * (0.4 + 0.6 * chance!(trip.count * 7 + 5));
    let n = trip.count * 7;
    let x = between!(n, -8.0, 4.8);
    // Under the vault, or along the front.
    if chance!(n + 1) < 0.6 {
        nav3d_goal_pos(me(), x, between!(n + 2, 2.8, 4.4), between!(n + 3, -2.9, -1.3));
    } else {
        nav3d_goal_pos(me(), x, between!(n + 2, 2.2, 5.6), between!(n + 3, 0.6, 1.0));
    }
}

fn update(dt) {
    if nav3d_failed(me()) { travel!(); return; }
    if !nav3d_arrived(me()) && trip.count > 0 { return; }
    trip.wait -= dt;
    let at = get_translation(me());
    if trip.wait <= 0.0 || is_near!(at) { travel!(); }
}

fn is_near(at) {
    for gecko in entities_with_tag("Gecko") {
        let g = get_translation(gecko);
        if abs(g[0] - at[0]) + abs(g[1] - at[1]) + abs(g[2] - at[2]) < shy { return true; }
    }
    false
}
