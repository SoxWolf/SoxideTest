// Something that finds its way through the air by itself, from place to place
// of a box.
export let low = 5.5;
export let high = 24.0;
export let middle = [0.0, -4.0];
export let half = [8.0, 54.0];

let trips = 0;

fn chance(n) {
    let x = sin(to_float(me() % 1000) * 12.9898 + to_float(n) * 78.233) * 43758.5453;
    x - x.floor()
}

fn start() { set_off!(); }

fn set_off() {
    trips += 1;
    let n = trips * 3;
    nav3d_goal_pos(me(), middle[0] + (chance(n) * 2.0 - 1.0) * half[0], low + (high - low) * chance(n + 1), middle[1] + (chance(n + 2) * 2.0 - 1.0) * half[1]);
}

fn update(dt) { if nav3d_arrived(me()) || nav3d_failed(me()) { set_off!(); } }
