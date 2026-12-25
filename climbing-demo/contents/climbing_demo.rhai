// 1: over everything, 2: walls only, no ceilings. B raises and lowers the
// beam to the tower. Space, held: they let go. C goes from view to view: the
// cloister, under the vault, a gecko, a hunter, the beam. Left and right turn
// around the ruin, up and down change the height.

const GECKOS = 40;
const RAISED = 58.0;
const BEAM_SPEED = 24.0;
const VIEWS = 5;

let raised = false;
let swing = 0.0;
let view = 0;
let angle = 34.0;
let height = 2.0;
let eye = ();

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1: everywhere    2: no ceilings    B: beam    Space: let go    C: next view    Arrows: around the ruin",
                 30.0, "bottom", 0.0, -40.0, 1600.0, 40.0);
}

fn update(dt) {
    if key_just_pressed("1") { all_move!("climb"); }
    if key_just_pressed("2") { all_move!("climb_walls"); }
    let let_go = key_pressed("space");
    for i in 1..GECKOS + 1 { mover_crouch(find_by_name(`gecko ${i}`), let_go); }
    if key_just_pressed("b") { raised = !raised; }
    swing_beam!(dt);
    if key_just_pressed("c") {
        view = (view + 1) % VIEWS;
        eye = ();
    }
    look!(dt);
}

fn all_move(how) {
    for i in 1..GECKOS + 1 { nav3d_moves(find_by_name(`gecko ${i}`), how); }
}

fn swing_beam(dt) {
    let to = if raised { RAISED } else { 0.0 };
    if swing == to { return; }
    let step = BEAM_SPEED * dt;
    swing += (to - swing).max(-step).min(step);
    set_euler(find_by_name("beam"), 0.0, 0.0, swing);
}

fn look(dt) {
    let camera = find_by_name("camera");
    if view == 1 {
        set_translation(camera, 4.4, 1.15, -2.7);
        look_at(camera, -3.0, 3.6, -1.9);
        return;
    }
    if view == 2 { follow!(camera, find_by_name("gecko 17"), dt); return; }
    if view == 3 { follow!(camera, find_by_name("gecko 2"), dt); return; }
    if view == 4 {
        set_translation(camera, 5.4, 6.6, 3.4);
        look_at(camera, 7.6, 5.7, -2.1);
        return;
    }
    if key_pressed("left") { angle -= 40.0 * dt; }
    if key_pressed("right") { angle += 40.0 * dt; }
    if key_pressed("up") { height = (height + 4.0 * dt).min(12.0); }
    if key_pressed("down") { height = (height - 4.0 * dt).max(0.6); }
    let a = angle * 0.0174533;
    set_translation(camera, sin(a) * 8.2, height, -0.2 + cos(a) * 8.2);
    look_at(camera, -0.6, 2.65, -1.2);
}

// From behind and above the back of a gecko, whichever way that is up. Eased,
// so that its turns do not shake the view.
fn follow(camera, who, dt) {
    let at = get_translation(who);
    let ahead = get_forward(who);
    let out = climb_surface(who);
    if out.is_empty() { out = [0.0, 1.0, 0.0]; }
    let to = [0.0, 0.0, 0.0];
    for i in 0..3 { to[i] = at[i] - ahead[i] * 0.75 + out[i] * 0.55; }
    if eye == () { eye = to; }
    let soft = 1.0 - exp(-3.0 * dt);
    for i in 0..3 { eye[i] += (to[i] - eye[i]) * soft; }
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, at[0] + ahead[0] * 0.15, at[1] + ahead[1] * 0.15, at[2] + ahead[2] * 0.15);
}
