// Turns without end: the wheel of the mill.

// Degrees per second.
export let speed = 20.0;

fn update(dt) {
    set_rotation_2d(me(), get_rotation_2d(me()) + speed * dt);
}
