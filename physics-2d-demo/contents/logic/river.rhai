// A trigger: what falls into it floats up again, and drifts with the water.

// Height of the water.
export let surface = 2.3;
export let current = 0.6;

fn update(dt) {
    let ferry = find_by_name("ferry");
    for thing in touching_2d(me()) {
        let v = velocity_2d(thing);
        // The hero has no body, and the ferry goes its own way.
        if v.len() != 2 || thing == ferry { continue; }
        let deep = min(max(surface + 0.15 - get_position_2d(thing)[1], 0.0), 0.8);
        let slow = exp(-2.5 * dt);
        set_velocity_2d(thing, current + (v[0] - current) * slow, v[1] * slow + deep * 110.0 * dt);
    }
}
