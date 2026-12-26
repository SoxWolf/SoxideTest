// A platform that goes back and forth. It is a kinematic body: it only needs
// a velocity, and whoever stands on it rides along.

export let from = [0.0, 0.0];
export let to = [0.0, 0.0];
// World units per second.
export let speed = 2.5;
// Seconds of rest at each end.
export let rest = 0.8;

let back = false;
let resting = 0.0;

fn update(dt) {
    if resting > 0.0 {
        resting -= dt;
        return;
    }
    let at = get_position_2d(me());
    let goal = if back { from } else { to };
    let x = goal[0] - at[0];
    let y = goal[1] - at[1];
    let far = sqrt(x * x + y * y);
    if far < speed * dt {
        set_velocity_2d(me(), 0.0, 0.0);
        set_position_2d(me(), goal[0], goal[1]);
        back = !back;
        resting = rest;
        return;
    }
    set_velocity_2d(me(), x / far * speed, y / far * speed);
}
