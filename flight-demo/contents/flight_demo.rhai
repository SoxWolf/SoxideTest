// 1 to 5 shut and open the arches, G all of them. C goes from view to view:
// the lake, a gull, the eagle, under water. Left and right turn around the
// lake, up and down change the height.

const SHUT = -6.25;
const OPEN = -21.0;
const GATE_SPEED = 7.0;
const VIEWS = ["the lake", "a gull", "the eagle", "under water"];

let gates = [false, false, false, false, false];
let view = 0;
let angle = -16.0;
let height = 5.0;
let eye = ();

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1-5: shut an arch    G: all    C: next view    Arrows: around the lake", 30.0,
                 "bottom", 0.0, -40.0, 1400.0, 40.0);
}

fn update(dt) {
    for i in 0..5 {
        if key_just_pressed(`${i + 1}`) { gates[i] = !gates[i]; }
    }
    if key_just_pressed("g") {
        let shut = gates.some(|g| !g);
        for i in 0..5 { gates[i] = shut; }
    }
    for i in 0..5 { move_gate!(i, dt); }

    if key_just_pressed("c") {
        view = (view + 1) % VIEWS.len();
        eye = ();
    }
    look!(dt);
}

fn move_gate(i, dt) {
    let gate = find_by_name(`gate ${i + 1}`);
    let at = get_translation(gate);
    let to = if gates[i] { SHUT } else { OPEN };
    if at[1] == to { return; }
    let step = GATE_SPEED * dt;
    set_translation(gate, at[0], at[1] + (to - at[1]).max(-step).min(step), at[2]);
}

fn look(dt) {
    let camera = find_by_name("camera");
    if view == 1 { follow!(camera, find_by_name("gull 7"), 3.0, 0.8, dt); return; }
    if view == 2 { follow!(camera, find_by_name("eagle"), 5.0, 1.4, dt); return; }
    if key_pressed("left") { angle -= 40.0 * dt; }
    if key_pressed("right") { angle += 40.0 * dt; }
    if key_pressed("up") { height = (height + 6.0 * dt).min(22.0); }
    if key_pressed("down") { height = (height - 6.0 * dt).max(1.0); }
    let a = angle * 0.0174533;
    if view == 3 {
        set_translation(camera, sin(a) * 10.5, -2.4, cos(a) * 10.5);
        look_at(camera, 0.0, -1.9, 0.0);
        return;
    }
    set_translation(camera, sin(a) * 27.0, height, cos(a) * 27.0);
    look_at(camera, 0.0, 5.6, 0.0);
}

// From behind, eased so that its turns do not shake the view.
fn follow(camera, who, back, up, dt) {
    let at = get_translation(who);
    let v = mover_velocity(who);
    let speed = sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]).max(0.5);
    let to = [at[0] - v[0] / speed * back, at[1] - v[1] / speed * back + up, at[2] - v[2] / speed * back];
    if eye == () { eye = to; }
    let soft = 1.0 - exp(-4.0 * dt);
    for i in 0..3 { eye[i] += (to[i] - eye[i]) * soft; }
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, at[0], at[1] + up * 0.3, at[2]);
}
