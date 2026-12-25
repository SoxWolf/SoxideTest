// Two people with errands in a square. The files hold a few poses of theirs;
// how they get from one to the next is made while they go, by a network.
// WASD: walk, as you see it. 1 sit down, 2 look through the apples, 3 reach
// for the lantern, 4 warm the hands. Tab: lead the other one. N: with the
// network, or without. T: both by themselves; so they do after eight seconds
// without a key. Arrows or the right mouse button: look around, Z X: closer,
// farther. R: start over.

const NETWORK = "motionbricks.onnx";
const PEOPLE = ["man", "woman"];
// The pose, where the feet are and where they look (degrees), and from where
// they get into it.
const ERRANDS = [
    #{ clip: "sit", x: -1.6, z: -4.62, yaw: 0.0, from: [-1.6, -3.4] },
    #{ clip: "pick", x: 2.11, z: -0.49, yaw: 45.0, from: [1.4, -1.2] },
    #{ clip: "reach", x: -4.32, z: -1.44, yaw: -106.0, from: [-3.2, -1.2] },
    #{ clip: "warm", x: 2.56, z: -3.4, yaw: 90.0, from: [1.5, -3.4] },
];
const STAY = [7.0, 4.0, 4.0, 6.0];
const SPEED = 1.17;
const ALONE = 8.0;
// What stands in the way of who is led: x, z, radius.
const ROUND = [[-2.2, -4.6, 0.3], [-1.6, -4.6, 0.3], [-1.0, -4.6, 0.3], [3.2, -3.4, 0.5], [2.5, -0.1, 0.45], [3.35, -0.15, 0.5], [3.6, 0.75, 0.6], [4.1, -0.9, 0.5], [-5.3, -1.6, 0.35],
    [6.9, -5.4, 2.0], [-7.6, -5.4, 2.0], [2.4, -7.8, 1.6], [-5.9, -2.4, 0.5]];

let who = 0;
let alone = true;
let idle = 0.0;
let learned = true;
let does = [2, 1];           // the errand of each, -1 for none
let sent = [false, false];   // told to get into the pose
let stayed = [0.0, 0.0];
let yaw = 6.0;
let pitch = -4.5;
let far = 8.2;
let mouse = [0.0, 0.0];
let eye = [0.0, 1.0, -1.8];

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_panel("top", 0.0, 22.0, 1080.0, 52.0, 0.02, 0.03, 0.04, 0.5);
    ui_name_last("above");
    ui_add_panel("bottom", 0.0, -22.0, 1420.0, 88.0, 0.02, 0.03, 0.04, 0.5);
    ui_name_last("below");
    for panel in ["above", "below"] { ui_set_radius(panel, 12.0); }
    ui_add_label("", 28.0, "top", 0.0, 30.0, 1700.0, 40.0);
    ui_name_last("how");
    ui_add_label("WASD: walk    1 sit    2 apples    3 lantern    4 fire    Tab: the other one    N: with / without the network", 24.0, "bottom", 0.0, -64.0, 1880.0, 40.0);
    ui_add_label("T: by themselves    Arrows or right button: look    Z X: closer, farther    R: again", 24.0, "bottom", 0.0, -30.0, 1880.0, 40.0);
}

fn update(dt) {
    if key_just_pressed("r") {
        load_scene("scenes/errands.soxscene");
        return;
    }
    if key_just_pressed("n") {
        learned = !learned;
        for name in PEOPLE { motion_set_network(find_by_name(name), if learned { NETWORK } else { "" }); }
    }
    if key_just_pressed("tab") { who = 1 - who; }
    if key_just_pressed("t") { alone = !alone; idle = 0.0; }
    for i in 0..ERRANDS.len() {
        if key_just_pressed(`${i + 1}`) { send!(who, i); alone = false; idle = 0.0; }
    }
    for i in 0..PEOPLE.len() {
        let e = find_by_name(PEOPLE[i]);
        if i != who || !lead!(e, dt) { errand!(i, e, dt); }
    }
    look!(dt);
    tell!();
}

// Whether the player walks this one.
fn lead(e, dt) {
    let f = axis("s", "w");
    let s = axis("a", "d");
    if f == 0.0 && s == 0.0 {
        idle += dt;
        if idle > ALONE && !alone { alone = true; }
        if does[who] < 0 && !alone { motion_stop(e); }
        return does[who] < 0 && !alone;
    }
    idle = 0.0;
    alone = false;
    does[who] = -1;
    let a = yaw.to_radians();
    let long = hypot(f, s) / SPEED;
    walk!(who, e, (-sin(a) * f + cos(a) * s) / long, (-cos(a) * f - sin(a) * s) / long, true);
    true
}

fn send(i, errand) {
    // Nobody else does the same.
    if does[1 - i] == errand { does[1 - i] = (errand + 1) % ERRANDS.len(); sent[1 - i] = false; }
    does[i] = errand;
    sent[i] = false;
    stayed[i] = 0.0;
}

fn errand(i, e, dt) {
    if does[i] < 0 { send!(i, (does[1 - i] + 1) % ERRANDS.len()); }
    let it = ERRANDS[does[i]];
    let at = get_translation(e);
    if !sent[i] {
        let d = [it.from[0] - at[0], it.from[1] - at[2]];
        let left = hypot(d[0], d[1]);
        if left > 0.7 {
            walk!(i, e, d[0] / left * SPEED, d[1] / left * SPEED, false);
            return;
        }
        sent[i] = true;
        stayed[i] = 0.0;
        motion_to(e, it.clip, it.x, 0.0, it.z, it.yaw);
        return;
    }
    if motion_state(e) != "there" { return; }
    stayed[i] += dt;
    if stayed[i] > STAY[does[i]] && (alone || i != who) {
        let next = (does[i] + 1) % ERRANDS.len();
        if next == does[1 - i] { next = (next + 1) % ERRANDS.len(); }
        send!(i, next);
    }
}

// Not through the other one, nor (`led`) through what stands around.
fn walk(i, e, x, z, led) {
    let at = get_translation(e);
    let other = get_translation(find_by_name(PEOPLE[1 - i]));
    let way = [x, z];
    let d = [other[0] - at[0], other[2] - at[2]];
    let gap = hypot(d[0], d[1]).max(0.01);
    if gap < 1.5 && (d[0] * x + d[1] * z) > 0.0 {
        // Both pass on their right.
        let push = (1.5 - gap) * 1.6;
        way = [x - d[1] / gap * push, z + d[0] / gap * push];
    }
    if led {
        for r in ROUND + [[other[0], other[2], 0.2]] {
            let to = [r[0] - at[0], r[1] - at[2]];
            let l = hypot(to[0], to[1]).max(0.01);
            let into = (way[0] * to[0] + way[1] * to[1]) / l;
            if l < r[2] + 0.55 && into > 0.0 { way = [way[0] - to[0] / l * into, way[1] - to[1] / l * into]; }
        }
        if at[0].abs() > 9.0 && at[0] * way[0] > 0.0 { way[0] = 0.0; }
        if (at[2] > 5.0 && way[1] > 0.0) || (at[2] < -8.0 && way[1] < 0.0) { way[1] = 0.0; }
    }
    motion_go(e, way[0], way[1]);
}

fn tell() {
    let e = find_by_name(PEOPLE[who]);
    let how = if !learned { "without the network: the poses are only blended" }
        else if motion_has_network(e) { "with the network" }
        else { "motionbricks.onnx is missing or still being read: see README.md" };
    ui_set_text("how", `The ${PEOPLE[who]}, ${how}`);
}

fn look(dt) {
    let turn = axis("right", "left") * 70.0 * dt;
    let tilt = axis("down", "up") * 40.0 * dt;
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        turn -= (now[0] - mouse[0]) * 0.2;
        tilt -= (now[1] - mouse[1]) * 0.2;
    }
    mouse = now;
    yaw += turn;
    pitch = (pitch + tilt).max(-70.0).min(6.0);
    far = (far * exp(axis("z", "x") * dt)).max(2.0).min(14.0);
    // Near, it stays with who is led; from afar the whole place is in view.
    let at = get_translation(find_by_name(PEOPLE[who]));
    let near = ((9.0 - far) / 5.0).max(0.0).min(1.0);
    let to = [at[0] * near, 1.0, at[2] * near - 1.8 * (1.0 - near)];
    let k = 1.0 - exp(-3.0 * dt);
    for i in 0..3 { eye[i] += (to[i] - eye[i]) * k; }
    let ahead = direction(yaw, pitch);
    let camera = find_by_name("camera");
    set_translation(camera, eye[0] - ahead[0] * far, (eye[1] - ahead[1] * far).max(0.25), eye[2] - ahead[2] * far);
    look_at(camera, eye[0], eye[1], eye[2]);
}

fn direction(turn, tilt) {
    let a = turn.to_radians();
    let b = tilt.to_radians();
    [-sin(a) * cos(b), sin(b), -cos(a) * cos(b)]
}

fn axis(less, more) {
    let v = 0.0;
    if key_pressed(more) { v += 1.0; }
    if key_pressed(less) { v -= 1.0; }
    v
}
