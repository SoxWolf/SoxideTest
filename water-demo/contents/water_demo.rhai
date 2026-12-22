// WASD pushes the raft, Space drops a crate that floats, X a stone that
// sinks, R makes a ring in front of the raft.

const PUSH = 360.0;
const EDGE = 55.0;
const FOLLOW = 5.0;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("WASD: raft    Space: crate    X: stone    R: ring", 30.0,
                 "bottom", 0.0, -40.0, 1000.0, 40.0);
}

fn update(dt) {
    let raft = find_by_name("raft");
    let at = get_translation(raft);

    let x = 0.0;
    let z = 0.0;
    if key_pressed("d") { x += 1.0; }
    if key_pressed("a") { x -= 1.0; }
    if key_pressed("s") { z += 1.0; }
    if key_pressed("w") { z -= 1.0; }
    // No push outwards near the edge of the water: nothing solid is there.
    if (at[0] > EDGE && x > 0.0) || (at[0] < -EDGE && x < 0.0) { x = 0.0; }
    if (at[2] > EDGE && z > 0.0) || (at[2] < -EDGE && z < 0.0) { z = 0.0; }
    if x != 0.0 || z != 0.0 {
        physics_apply_impulse(raft, x * PUSH * dt, 0.0, z * PUSH * dt);
    }

    if key_just_pressed("space") {
        spawn_entity("entities/crate.soxentity", at[0] + 2.5, 5.0, at[2] - 4.0);
    }
    if key_just_pressed("x") {
        spawn_entity("entities/stone.soxentity", at[0] - 2.5, 5.0, at[2] - 4.0);
    }
    if key_just_pressed("r") {
        water_splash(at[0], at[2] - 5.0, 0.8, 0.5);
    }

    // Eased, so the raft rocking on the waves does not shake the view.
    let camera = find_by_name("camera");
    let from = get_translation(camera);
    let ease = 1.0 - exp(-FOLLOW * dt);
    set_translation(camera,
        from[0] + (at[0] - from[0]) * ease,
        7.0,
        from[2] + (at[2] + 14.0 - from[2]) * ease);
}
