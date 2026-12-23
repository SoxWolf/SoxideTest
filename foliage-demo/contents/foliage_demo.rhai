// WASD walk (Shift runs), Space jumps, arrows or the right mouse button turn
// the view. Left mouse button: iron ball. E: axe. G: grenade where you look.
// H: downwash over your head. V: calm, breeze, storm. M: mow. R: start over.

const TURN_SPEED = 110.0;
const DRAG = 0.22;
const ARM = 4.2;
const BALL_SPEED = 32.0;
const AXE = 95.0;
const AXE_REACH = 3.2;
const WINDS = [0.5, 5.0, 15.0];
const WIND_NAMES = ["calm", "breeze", "storm"];
const HOVER = 5.0;

let yaw = 0.0;
let pitch = -8.0;
let eye = [0.0, 2.0, 14.0];
let started = false;
let mouse = [0.0, 0.0];
let thrown = [];
let wind = 1;
let hovering = false;
let broken = 0;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("WASD walk   Shift run   Space jump   Arrows / right button: look   Left button: iron ball   E axe   G grenade   H helicopter   V wind   M mow   R again",
                 24.0, "bottom", 0.0, -36.0, 1880.0, 40.0);
    ui_add_label("+", 34.0, "center", 0.0, 0.0, 40.0, 40.0);
}

fn update(dt) {
    if key_just_pressed("r") {
        load_scene("scenes/meadow.soxscene");
        return;
    }
    let player = find_by_name("player");
    let camera = find_by_name("camera");

    if key_pressed("left") { yaw += TURN_SPEED * dt; }
    if key_pressed("right") { yaw -= TURN_SPEED * dt; }
    if key_pressed("up") { pitch += TURN_SPEED * 0.6 * dt; }
    if key_pressed("down") { pitch -= TURN_SPEED * 0.6 * dt; }
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        yaw -= (now[0] - mouse[0]) * DRAG;
        pitch -= (now[1] - mouse[1]) * DRAG;
    }
    mouse = now;
    pitch = pitch.max(-70.0).min(50.0);

    let turn = yaw.to_radians();
    let tilt = pitch.to_radians();
    let ahead = [-sin(turn), 0.0, -cos(turn)];
    let right = [cos(turn), 0.0, -sin(turn)];
    let aim = [ahead[0] * cos(tilt), sin(tilt), ahead[2] * cos(tilt)];

    walk(player, ahead, right);

    let at = get_translation(player);
    let pivot = [at[0] + right[0] * 0.85, at[1] + 0.85, at[2] + right[2] * 0.85];
    let back = spherecast(pivot[0], pivot[1], pivot[2], -aim[0], -aim[1], -aim[2], 0.25, ARM, player);
    let arm = if back == () { ARM } else { back.distance };
    // Eased, but never behind what blocks the view.
    let ease = if started { 1.0 - exp(-18.0 * dt) } else { 1.0 };
    for i in 0..3 {
        let goal = pivot[i] - aim[i] * arm;
        eye[i] += (goal - eye[i]) * ease;
    }
    started = true;
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, eye[0] + aim[0], eye[1] + aim[1], eye[2] + aim[2]);

    let seen = raycast(eye[0], eye[1], eye[2], aim[0], aim[1], aim[2], 120.0, player);

    if mouse_just_pressed("left") {
        let from = [pivot[0] + aim[0] * 0.9, pivot[1] + aim[1] * 0.9, pivot[2] + aim[2] * 0.9];
        let to = if seen == () { [eye[0] + aim[0] * 60.0, eye[1] + aim[1] * 60.0, eye[2] + aim[2] * 60.0] } else { seen.point };
        let way = [to[0] - from[0], to[1] - from[1], to[2] - from[2]];
        let long = sqrt(way[0] * way[0] + way[1] * way[1] + way[2] * way[2]).max(0.01);
        let ball = spawn_entity("entities/ball.soxentity", from[0], from[1], from[2]);
        thrown.push(#{ entity: ball, x: way[0] / long, y: way[1] / long + 0.02, z: way[2] / long });
    }
    // A ball flies once the physics has seen it.
    let waiting = [];
    for b in thrown {
        if !physics_set_linvel(b.entity, b.x * BALL_SPEED, b.y * BALL_SPEED, b.z * BALL_SPEED) {
            waiting.push(b);
        }
    }
    thrown = waiting;

    if key_just_pressed("e") {
        let spot = raycast(pivot[0], pivot[1], pivot[2], aim[0], aim[1], aim[2], AXE_REACH, player);
        if spot != () {
            hit(spot.point[0], spot.point[1], spot.point[2], ahead[0], 0.0, ahead[2], AXE, 0.25);
        }
    }
    if key_just_pressed("g") && seen != () {
        let p = seen.point;
        explosion(p[0], p[1] + 0.3, p[2], 6.0, 420.0, 11.0);
        spawn_entity("entities/explosion.soxentity", p[0], p[1] + 0.3, p[2]);
    }
    if key_just_pressed("v") {
        wind = (wind + 1) % WINDS.len();
        set_wind_speed(find_by_name("breeze"), WINDS[wind]);
    }
    if key_just_pressed("h") { hovering = !hovering; }
    let rotor = find_by_name("downwash");
    if hovering {
        set_translation(rotor, at[0] + ahead[0] * 7.0, at[1] + HOVER, at[2] + ahead[2] * 7.0);
    } else {
        set_translation(rotor, 0.0, -200.0, 0.0);
    }
    if key_pressed("m") {
        for name in ["grass", "tall grass", "flowers"] {
            foliage_paint(find_by_name(name), at[0] + ahead[0] * 1.5, at[2] + ahead[2] * 1.5, 1.2, 0.0);
        }
    }
    broken += breaks().len();

    hud_text(30.0, 30.0, 26.0, "Wind: " + WIND_NAMES[wind] + if hovering { "   Helicopter" } else { "" });
    hud_text(30.0, 64.0, 26.0, "Broken: " + broken);
}

fn walk(player, ahead, right) {
    let f = 0.0;
    let s = 0.0;
    if key_pressed("w") { f += 1.0; }
    if key_pressed("s") { f -= 1.0; }
    if key_pressed("d") { s += 1.0; }
    if key_pressed("a") { s -= 1.0; }
    let long = sqrt(f * f + s * s).max(1.0);
    let pace = if key_pressed("shift") { 1.0 } else { 0.55 };
    mover_input(player, (ahead[0] * f + right[0] * s) * pace / long,
                (ahead[2] * f + right[2] * s) * pace / long);
    if key_just_pressed("space") { mover_jump(player); }
}
