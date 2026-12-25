// On every gull and carp: from one side of the aqueduct to the other, and
// back. The way there is found by the engine (`nav_agent_3d`).

// Between which heights it goes, metres.
export let low = 2.5;
export let high = 8.5;
// How far from the aqueduct it turns back, metres.
export let near = 20.0;
export let far = 38.0;
// Tag others find it by.
export let kind = "Gull";
// How much it leans into its turns; 0 = it stays level.
export let lean = 0.35;

let trip = #{ count: 0, side: 1.0, body: 0, yaw: 0.0, was: (), roll: 0.0, pitch: 0.0 };

// The same for the same numbers: every run looks alike.
fn chance(n) {
    let x = sin(to_float(me() % 1000) * 12.9898 + to_float(n) * 78.233) * 43758.5453;
    x - x.floor()
}

fn start() {
    add_tag(me(), kind);
    trip.body = children_of(me())[0];
    trip.side = if get_translation(me())[2] > 0.0 { 1.0 } else { -1.0 };
    turn_back!();
}

fn turn_back() {
    trip.side = -trip.side;
    trip.count += 1;
    let n = trip.count * 3;
    nav3d_goal_pos(me(), (chance(n) - 0.5) * 30.0, low + (high - low) * chance(n + 1),
                   trip.side * (near + (far - near) * chance(n + 2)));
}

fn update(dt) {
    if nav3d_arrived(me()) || nav3d_failed(me()) { turn_back!(); }
    if lean > 0.0 && dt > 0.0 { bank!(dt); }
}

// The engine turns it to where it goes; that it leans and climbs is only looks.
fn bank(dt) {
    let yaw = get_euler(me())[1];
    let turn = yaw - trip.yaw;
    if turn > 180.0 { turn -= 360.0; }
    if turn < -180.0 { turn += 360.0; }
    trip.yaw = yaw;
    let v = mover_velocity(me());
    let flat = sqrt(v[0] * v[0] + v[2] * v[2]);
    let soft = 1.0 - exp(-4.0 * dt);
    let roll = (turn / dt * lean).max(-55.0).min(55.0);
    let pitch = (atan(v[1], flat + 0.5) * 57.3 * 0.6).max(-35.0).min(35.0);
    trip.roll += (roll - trip.roll) * soft;
    trip.pitch += (pitch - trip.pitch) * soft;
    // The body looks the other way round than what carries it.
    set_euler(trip.body, -trip.pitch, 180.0, -trip.roll);
}
