// Slides up while it is open, and down again after.

export let open = false;
// How far it slides, in world units.
export let height = 2.9;
export let speed = 4.0;

let shut = 0.0;

fn start() { shut = get_position_2d(me())[1]; }

fn update(dt) {
    let y = get_position_2d(me())[1];
    let goal = if open { shut + height } else { shut };
    let way = goal - y;
    let step = speed * dt;
    // The last bit in one frame, not past the goal.
    let v = if way > step { speed } else if way < -step { -speed } else { way / dt };
    set_velocity_2d(me(), 0.0, v);
}
