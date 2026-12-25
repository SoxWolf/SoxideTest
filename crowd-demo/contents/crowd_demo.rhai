// The flock and its gates. 1: to the other meadow, 2: to the fountain in the
// square. G, H, J: open or shut the main, the north and the south gate. V: the
// flock avoids its own crowds, or not. C goes from view to view: the whole
// village, the main gate, a sheep, the square, from above. Arrows: around and
// higher in the first one.

const FLOCK = 300;
const MEADOW = 55.0;
const END = -25.4;
const GATES = ["main gate", "north gate", "south gate"];
const KEYS = ["g", "h", "j"];
const SWING = 70.0;
const VIEWS = 5;

let sheep = [];
let inside = [];
let passed = [0, 0, 0];
let side = -1.0;
let shut = [false, false, false];
let angle = [90.0, 90.0, 90.0];
let avoid = true;
let next = 0;
let clock = 0.0;
let rests = 0;
let view = 0;
let around = 0.0;
let height = 13.0;
let eye = ();

fn start() {
    for i in 1..FLOCK + 1 {
        let one = find_by_name(`sheep ${i}`);
        sheep.push(one);
        inside.push(get_translation(one)[0] > END);
    }
    for i in 0..3 { hang!(i); }
    nav_rebuild();
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1: other meadow    2: fountain    G H J: main, north, south gate    V: avoid crowds    C: next view    Arrows: around",
                 28.0, "bottom", 0.0, -36.0, 1700.0, 40.0);
    ui_add_label("", 28.0, "top", 0.0, 36.0, 1700.0, 40.0);
    ui_name_last("counts");
    tell!();
}

fn update(dt) {
    if key_just_pressed("1") {
        side = -side;
        passed = [0, 0, 0];
        for i in 0..FLOCK { nav_goal_pos(sheep[i], side * MEADOW + spot!(i)[0], 0.0, spot!(i)[1]); }
        tell!();
    }
    if key_just_pressed("2") {
        for i in 0..FLOCK { nav_goal_pos(sheep[i], 0.0, 0.0, -5.6); }
    }
    if key_just_pressed("v") {
        avoid = !avoid;
        crowd_avoid(avoid);
        tell!();
    }
    for i in 0..3 {
        if key_just_pressed(KEYS[i]) { shut[i] = !shut[i]; tell!(); }
        let to = if shut[i] { 0.0 } else { 90.0 };
        if angle[i] != to {
            angle[i] += (to - angle[i]).max(-SWING * dt).min(SWING * dt);
            hang!(i);
        }
    }
    count!();
    graze!(dt);
    if key_just_pressed("c") { view = (view + 1) % VIEWS; eye = (); }
    look!(dt);
}

// Rings around the middle of a meadow, a sheep's length apart.
fn spot(i) {
    let r = 1.02 * sqrt(i + 0.5);
    let a = i * 2.39996;
    [cos(a) * r * 1.05, sin(a) * r]
}

// Both leaves of a gate. At 90 degrees they stand open, along the lane.
fn hang(i) {
    set_euler(find_by_name(`${GATES[i]} left`), 0.0, -90.0 + angle[i], 0.0);
    set_euler(find_by_name(`${GATES[i]} right`), 0.0, 90.0 - angle[i], 0.0);
}

// Who went through which gate since the flock set out. A fifth of them at a
// time is enough. One counts as through a good step past the gate, so that
// nobody is counted twice for being jostled.
fn count() {
    let i = next % 5;
    next += 1;
    let news = false;
    while i < FLOCK {
        let p = get_translation(sheep[i]);
        if inside[i] == (p[0] < END - 1.5) && abs(p[0] - END) > 1.5 {
            inside[i] = !inside[i];
            let gate = if p[2] < -8.0 { 1 } else if p[2] > 8.0 { 2 } else { 0 };
            passed[gate] += 1;
            news = true;
        }
        i += 5;
    }
    if news { tell!(); }
}

fn tell() {
    let text = `Main gate${if shut[0] { " (shut)" } else { "" }}: ${passed[0]}`
        + `     North${if shut[1] { " (shut)" } else { "" }}: ${passed[1]}`
        + `     South${if shut[2] { " (shut)" } else { "" }}: ${passed[2]}`
        + `     Avoid crowds: ${if avoid { "yes" } else { "no" }}`;
    ui_set_text("counts", text);
}

// Now and then one of those that stand looks for better grass.
fn graze(dt) {
    clock += dt;
    if clock < 0.4 { return; }
    clock = 0.0;
    rests += 1;
    let i = (chance!(rests) * FLOCK).floor().to_int() % FLOCK;
    let p = get_translation(sheep[i]);
    if abs(p[0] - side * MEADOW) > 16.0 { return; }
    if mover_speed!(sheep[i]) > 0.1 { return; }
    nav_goal_pos(sheep[i], p[0] + chance!(rests + 0.3) * 5.0 - 2.5, p[1], p[2] + chance!(rests + 0.6) * 5.0 - 2.5);
}

// The same for the same numbers: every run looks alike.
fn chance(n) {
    let x = sin(to_float(n) * 78.233) * 43758.5453;
    x - x.floor()
}

fn mover_speed(e) {
    let v = mover_velocity(e);
    sqrt(v[0] * v[0] + v[2] * v[2])
}

fn look(dt) {
    let camera = find_by_name("camera");
    if view == 1 {
        set_translation(camera, -36.5, 2.3, 4.6);
        look_at(camera, -24.0, 1.0, -0.6);
        return;
    }
    if view == 2 { follow!(camera, sheep[40], dt); return; }
    if view == 3 {
        set_translation(camera, 7.6, 3.2, -12.6);
        look_at(camera, -2.5, 0.7, -3.0);
        return;
    }
    if view == 4 {
        set_translation(camera, -26.0, 52.0, 17.0);
        look_at(camera, -26.0, 0.0, -1.0);
        return;
    }
    if key_pressed("left") { around -= 30.0 * dt; }
    if key_pressed("right") { around += 30.0 * dt; }
    if key_pressed("up") { height = (height + 10.0 * dt).min(60.0); }
    if key_pressed("down") { height = (height - 10.0 * dt).max(3.0); }
    let a = (around - 57.4) * 0.0174533;
    set_translation(camera, -15.0 + sin(a) * 38.0, height, -1.5 + cos(a) * 38.0);
    look_at(camera, -15.0, 0.0, -1.5);
}

fn follow(camera, who, dt) {
    let at = get_translation(who);
    let ahead = get_forward(who);
    let to = [at[0] - ahead[0] * 3.0, at[1] + 1.4, at[2] - ahead[2] * 3.0];
    if eye == () { eye = to; }
    let soft = 1.0 - exp(-2.5 * dt);
    for i in 0..3 { eye[i] += (to[i] - eye[i]) * soft; }
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, at[0] + ahead[0] * 1.5, at[1] + 0.2, at[2] + ahead[2] * 1.5);
}
