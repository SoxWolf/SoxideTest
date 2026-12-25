// A leaf on the wind. It leaves the view on one side and comes back on the
// other, so a few of them are enough for the whole valley.

export let begin = 0.0;
// World units per second.
export let speed = 1.0;

const HALF_VIEW = 14.0;

let time = 0.0;

fn start() { time = begin * 40.0; }

fn update(dt) {
    time += dt;
    let at = get_position_2d(me());
    let eye = get_position_2d(find_by_name("camera"))[0];
    let x = at[0] + (speed + sin(time * 0.9) * 0.4) * dt;
    let y = at[1] + (sin(time * 1.7) * 0.5 - 0.22) * dt;
    if x > eye + HALF_VIEW { x -= HALF_VIEW * 2.0; }
    if x < eye - HALF_VIEW { x += HALF_VIEW * 2.0; }
    if y < 2.0 { y += 10.0; }
    set_position_2d(me(), x, y);
    set_rotation_2d(me(), get_rotation_2d(me()) + (60.0 + sin(time * 2.3) * 90.0) * dt);
}
