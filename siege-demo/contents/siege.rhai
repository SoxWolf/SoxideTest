// A castle under fire. Left mouse button or Space: the gun fires where you
// look. 1 behind the gun, 2 before the wall, 3 at the mason's bin. F, held: gravel falls where you look. G: a powder keg goes off there.
// N: chips and splinters on or off. WASD, Q, E: fly, Shift faster. Arrows or
// the right mouse button: look around. R: start over.

const SPEED = 46.0;         // of a ball, metres a second
const GRAVITY = 9.81;
const PINS = [0.8, 1.14, 19.0];
const MUZZLE = 1.75;        // from the pins to the mouth
const LOAD = 0.9;           // seconds between two shots
const BIN = [-6.4, 0.0, 6.6];
const BIN_STONES = 5200;
const VIEWS = [            // where one stands, and the way one looks
    [[4.6, 2.9, 24.6], 12.0, -1.4],
    [[7.2, 2.6, 9.5], 8.0, -4.0],
    [[-5.0, 2.6, 11.5], 14.0, -22.0],
];
const LINGER = 7.0;         // seconds until smoke and dust are gone for good

let eye = [4.6, 2.9, 24.6];
let yaw = 12.0;
let pitch = -1.4;
let mouse = [0.0, 0.0];
let flying = ();            // a ball the physics has not seen yet
let loaded = 0.0;
let recoil = 0.0;
let clouds = [];
let clock = 0.0;
let filled = 0;
let broken = 0;
let told = 0.0;
let frame = 1.0 / 60.0;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("", 28.0, "top", 0.0, 30.0, 1700.0, 40.0);
    ui_name_last("counts");
    ui_add_label("+", 34.0, "center", 0.0, 0.0, 40.0, 40.0);
    ui_add_label("1-3: views    Left button: fire    F: gravel    G: powder keg    N: chips on / off    WASD, Q, E: fly    Arrows or right button: look    R: again", 24.0, "bottom", 0.0, -34.0, 1880.0, 40.0);
}

fn update(dt) {
    clock += dt;
    if key_just_pressed("r") {
        load_scene("scenes/siege.soxscene");
        return;
    }
    for i in 0..VIEWS.len() {
        if key_just_pressed(`${i + 1}`) {
            let v = VIEWS[i];
            eye = v[0];
            yaw = v[1];
            pitch = v[2];
        }
    }
    fly!(dt);
    let ahead = direction(yaw, pitch);
    let camera = find_by_name("camera");
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, eye[0] + ahead[0], eye[1] + ahead[1], eye[2] + ahead[2]);

    // The mason has been busy: his bin is full of gravel.
    if filled < BIN_STONES && clock > 0.3 {
        rubble(BIN[0], 1.3, BIN[2], 130, #{ material: "materials/gravel.soxmaterial", width: 1.9, height: 0.5, depth: 1.2, vy: -1.5, smallest: 0.03, largest: 0.10 });
        filled += 130;
    }

    let seen = raycast(eye[0], eye[1], eye[2], ahead[0], ahead[1], ahead[2], 150.0);
    let aim = if seen == () { [eye[0] + ahead[0] * 60.0, eye[1] + ahead[1] * 60.0, eye[2] + ahead[2] * 60.0] } else { seen.point };
    gun!(aim, dt);
    if key_pressed("f") && seen != () {
        let p = seen.point;
        rubble(p[0], p[1] + 3.0, p[2], (1500.0 * dt).to_int().max(1), #{ material: "materials/gravel.soxmaterial", width: 0.5, height: 0.8, depth: 0.5, vy: -3.0, scatter: 0.4, smallest: 0.03, largest: 0.12, seed: (clock * 1000.0).to_int() });
    }
    if key_just_pressed("g") && seen != () {
        let p = seen.point;
        explosion(p[0], p[1] + 0.3, p[2], 5.0, 380.0, 11.0);
        cloud!("entities/explosion.soxentity", p[0], p[1] + 0.3, p[2]);
    }
    if key_just_pressed("n") { set_graphics("rubble", !get_graphics("rubble")); }

    let puffs = 0;
    for b in breaks() {
        broken += 1;
        if puffs < 2 && b.volume > 0.05 && !b.plant { cloud!("entities/dust.soxentity", b.x, b.y, b.z); puffs += 1; }
    }
    for c in clouds { if clock > c.ends { despawn(c.entity); } }
    clouds = clouds.filter(|c| c.ends > clock);

    frame += (dt - frame) * 0.05;
    told -= dt;
    if told <= 0.0 {
        told = 0.2;
        let chips = if get_graphics("rubble") { `${rubble_count()} chips and stones` } else { "Chips are off" };
        ui_set_text("counts", `${chips}     ${broken} times something broke     ${(1.0 / frame).round().to_int()} frames a second`);
    }
}

// The way a ball must leave to come down on `to`: the flatter of the two.
fn throw_at(to) {
    let d = [to[0] - PINS[0], to[1] - PINS[1], to[2] - PINS[2]];
    let far = hypot(d[0], d[2]).max(0.5);
    let v = SPEED * SPEED;
    let root = v * v - GRAVITY * (GRAVITY * far * far + 2.0 * d[1] * v);
    let lift = if root < 0.0 { 1.0 } else { (v - sqrt(root)) / (GRAVITY * far) };
    let long = sqrt(1.0 + lift * lift);
    [d[0] / far / long, lift / long, d[2] / far / long]
}

fn gun(aim, dt) {
    let way = throw_at!(aim);
    recoil *= exp(-3.5 * dt);
    loaded -= dt;
    let at = [PINS[0] - way[0] * recoil, PINS[1], PINS[2] - way[2] * recoil];
    let barrel = find_by_name("gun");
    set_translation(barrel, at[0], at[1], at[2]);
    look_at(barrel, at[0] + way[0], at[1] + way[1], at[2] + way[2]);
    let carriage = find_by_name("carriage");
    set_translation(carriage, at[0], 0.0, at[2]);
    look_at(carriage, at[0] + way[0], 0.0, at[2] + way[2]);

    // It flies once the physics has seen it.
    if flying != () {
        let w = flying.way;
        if physics_set_linvel(flying.entity, w[0] * SPEED, w[1] * SPEED, w[2] * SPEED) { flying = (); }
    }
    if (mouse_just_pressed("left") || key_pressed("space")) && loaded <= 0.0 && flying == () {
        let m = [PINS[0] + way[0] * MUZZLE, PINS[1] + way[1] * MUZZLE, PINS[2] + way[2] * MUZZLE];
        flying = #{ entity: spawn_entity("entities/shot.soxentity", m[0], m[1], m[2]), way: way };
        let smoke = cloud!("entities/muzzle.soxentity", m[0], m[1], m[2]);
        look_at(smoke, m[0] + way[0], m[1] + way[1], m[2] + way[2]);
        loaded = LOAD;
        recoil = 0.55;
    }
}

fn cloud(path, x, y, z) {
    let made = spawn_entity(path, x, y, z);
    clouds.push(#{ entity: made, ends: clock + LINGER });
    made
}

fn direction(yaw, pitch) {
    let a = yaw.to_radians();
    let b = pitch.to_radians();
    [-sin(a) * cos(b), sin(b), -cos(a) * cos(b)]
}

fn fly(dt) {
    yaw += axis("right", "left") * 70.0 * dt;
    pitch += axis("down", "up") * 45.0 * dt;
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        yaw -= (now[0] - mouse[0]) * 0.2;
        pitch -= (now[1] - mouse[1]) * 0.2;
    }
    mouse = now;
    pitch = pitch.max(-85.0).min(85.0);
    let ahead = direction(yaw, pitch);
    let a = yaw.to_radians();
    let step = dt * if key_pressed("shift") { 16.0 } else { 5.0 };
    let f = axis("s", "w") * step;
    let s = axis("a", "d") * step;
    eye = [
        eye[0] + ahead[0] * f + cos(a) * s,
        (eye[1] + ahead[1] * f + axis("q", "e") * step).max(0.4),
        eye[2] + ahead[2] * f - sin(a) * s,
    ];
}

fn axis(less, more) {
    (if key_pressed(more) { 1.0 } else { 0.0 }) - (if key_pressed(less) { 1.0 } else { 0.0 })
}
