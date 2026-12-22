// 1, 2, 3 choose a creature. Space pushes it away from the camera (hold
// Shift for a hard push), H strikes one arm or leg, B throws a crate at it,
// L makes it limp and back, R puts everything back. The arrows turn and
// raise the camera.

const NAMES = ["person", "dog", "spider"];
const PUSH = 1.2;
const HARD_PUSH = 4.0;
const THROW_SPEED = 9.0;
const DISTANCE = 5.0;
const TURN_SPEED = 90.0;
const FOLLOW = 5.0;

let chosen = 0;
let thrown = [];
let limp = [false, false, false];
let angle = 15.0;
let height = 1.7;
let look = [0.0, 0.8, 0.0];

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1/2/3: who    Space: push (+Shift: hard)    H: strike a limb    B: crate    L: limp    R: again    Arrows: camera",
                 26.0, "bottom", 0.0, -40.0, 1700.0, 40.0);
}

fn update(dt) {
    for i in 0..NAMES.len() {
        if key_just_pressed((i + 1).to_string()) { chosen = i; }
    }
    if key_pressed("left") { angle -= TURN_SPEED * dt; }
    if key_pressed("right") { angle += TURN_SPEED * dt; }
    if key_pressed("up") { height = (height + 2.0 * dt).min(6.0); }
    if key_pressed("down") { height = (height - 2.0 * dt).max(0.4); }
    if key_just_pressed("r") {
        load_scene("scenes/creatures.soxscene");
        return;
    }

    let who = find_by_name(NAMES[chosen]);
    let at = body_center(who);
    if at.is_empty() { at = get_translation(who); }

    let turn = angle.to_radians();
    let away = [-sin(turn), 0.0, -cos(turn)];

    if key_just_pressed("space") {
        let speed = if key_pressed("shift") { HARD_PUSH } else { PUSH };
        let push = speed * body_mass(who);
        body_hit(who, at[0], at[1], at[2], away[0] * push, 0.0, away[2] * push);
    }
    if key_just_pressed("h") {
        // On its left, half way up.
        let side = get_right(who);
        let blow = 0.12 * body_mass(who);
        body_hit(who, at[0] - side[0], at[1] + 0.1, at[2] - side[2],
                 away[0] * blow, 0.0, away[2] * blow);
    }
    if key_just_pressed("l") {
        limp[chosen] = !limp[chosen];
        body_set_mode(who, if limp[chosen] { "limp" } else { "animated" });
    }

    // Eased, so the view does not shake with the creature.
    let ease = 1.0 - exp(-FOLLOW * dt);
    for i in 0..3 {
        look[i] += (at[i] - look[i]) * ease;
    }
    let eye = [look[0] - away[0] * DISTANCE, height, look[2] - away[2] * DISTANCE];
    let camera = find_by_name("camera");
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, look[0], look[1], look[2]);

    if key_just_pressed("b") {
        let from = [at[0] - away[0] * 3.0, at[1] + 0.35, at[2] - away[2] * 3.0];
        let crate_ = spawn_entity("entities/crate.soxentity", from[0], from[1], from[2]);
        thrown.push(#{ entity: crate_, x: away[0], z: away[2] });
    }
    // A new crate can be thrown once the physics has seen it.
    thrown.retain(|c| !physics_set_linvel(c.entity, c.x * THROW_SPEED, 1.0, c.z * THROW_SPEED));

    hud_text(30.0, 30.0, 26.0, NAMES[chosen] + ": " + body_state(who));
}
