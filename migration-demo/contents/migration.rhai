// The great migration. 1: they walk, 2: they gallop. K: a crowd, or every
// animal on its own. C goes from view to view: the ford, the water, one of
// them, from above. Arrows: around and higher in the first one.

const LANES = 42;
const APART = 1.4;      // metres between two lanes
const GAP = [2.7, 3.6]; // from one animal to the next: at least, and at most that much more
const END = 230.0;      // they come from here and go there, then start again
const TURNS = 12;       // frames until an animal looks where it goes again
const NEAR = 14.0;      // metres from the camera within which each has a pose of its own
const WALK = [0.82, "walk"];
const GALLOP = [0.589, "gallop"]; // seconds a step takes
const VIEWS = 4;

let herd = [];
let lane = [];
let next = 0;
let gait = WALK;
let crowd = true;
let changed = 0;
let frame = 1.0 / 60.0;
let told = 0.0;
let view = 0;
let around = 0.0;
let height = 21.0;
let eye = ();

fn start() {
    let n = 0;
    for l in 0..LANES {
        let off = (l - (LANES - 1) / 2.0) * APART;
        // Looser towards the sides.
        let loose = 1.0 + 2.2 * (abs(off) / (LANES * APART / 2.0)) ** 3.0;
        let x = -END + chance!(l * 7.7) * 4.0;
        while x < END {
            n += 1;
            let zebra = chance!((x / 34.0).floor() + (l / 7) * 91.3) < 0.16;
            let one = spawn_entity(if zebra { "entities/zebra.soxentity" } else { "entities/gnu.soxentity" });
            let size = 0.88 + 0.22 * chance!(n * 1.31);
            set_scale(one, size, size, size);
            herd.push(one);
            lane.push(off + chance!(n * 2.17) * 0.35);
            let z = way!(x) + off;
            set_translation(one, x, ground!(x, z), z);
            anim_speed(one, 0.90 + 0.20 * chance!(l * 3.1));
            anim_seek(one, chance!(n * 0.73) * WALK[0]);
            turn!(n - 1);
            x += (GAP[0] + GAP[1] * chance!(n * 5.3)) * loose;
        }
    }
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1: walk    2: gallop    K: as a crowd or one by one    C: next view    Arrows: around", 28.0, "bottom", 0.0, -36.0, 1700.0, 40.0);
    ui_add_label("", 28.0, "top", 0.0, 36.0, 1700.0, 40.0);
    ui_name_last("counts");
}

fn update(dt) {
    if key_just_pressed("1") { gait = WALK; changed = herd.len(); }
    if key_just_pressed("2") { gait = GALLOP; changed = herd.len(); }
    if key_just_pressed("k") {
        crowd = !crowd;
        for one in herd { anim_crowd(one, if crowd { NEAR } else { -1.0 }); }
    }
    let i = next;
    next = (next + 1) % TURNS;
    while i < herd.len() {
        turn!(i);
        if changed > 0 {
            anim_play(herd[i], gait[1]);
            anim_seek(herd[i], chance!(i * 0.73) * gait[0]);
            changed -= 1;
        }
        i += TURNS;
    }
    frame += (dt - frame) * 0.05;
    told -= dt;
    if told <= 0.0 {
        told = 0.5;
        ui_set_text("counts", `${herd.len()} animals, ${if crowd { "as a crowd" } else { "one by one" }}     ${(1.0 / frame).round().to_int()} frames a second`);
    }
    if key_just_pressed("c") { view = (view + 1) % VIEWS; eye = (); }
    look!(dt);
}

// `tools/make_plain.py` has these two as well.
fn way(x) { 17.0 * sin(x * 0.0205) }

fn ground(x, z) {
    let swell = 0.75 + 0.45 * sin(x * 0.031 + 1.3) * sin(z * 0.043 + 0.4) + 0.25 * sin(x * 0.071 + z * 0.02);
    let bank = (x - 9.0 * sin(z * 0.028)) / 13.0;
    let bed = exp(-bank * bank * bank * bank);
    swell + (-0.52 - swell) * bed
}

// Their steps carry them (root motion); this keeps them on their way.
fn turn(i) {
    let one = herd[i];
    let p = get_translation(one);
    let x = p[0];
    if x > END { x -= 2.0 * END; set_translation(one, x, ground!(x, way!(x) + lane[i]), way!(x) + lane[i]); }
    let z = if x == p[0] { p[2] } else { way!(x) + lane[i] };
    let ahead = way!(x + 3.0) + lane[i] - z;
    let here = ground!(x, z);
    let there = ground!(x + 1.0, z + ahead / 3.0);
    // A little up or down at a time, so that nobody jumps.
    if x == p[0] { set_translation(one, x, p[1] + (here - p[1]) * 0.35, z); }
    set_euler(one, -atan(there - here) * 57.2958, 90.0 - atan(ahead / 3.0) * 57.2958, 0.0);
}

// The same for the same numbers: every run looks alike.
fn chance(n) {
    let x = sin(to_float(n) * 78.233 + 0.7) * 43758.5453;
    x - x.floor()
}

fn look(dt) {
    let camera = find_by_name("camera");
    if view == 1 {
        set_translation(camera, 11.0, 0.85, 34.0);
        look_at(camera, 1.0, 0.75, 8.0);
        return;
    }
    if view == 2 { follow!(camera, herd[herd.len() - 40], dt); return; }
    if view == 3 {
        set_translation(camera, -2.0, 95.0, 1.0);
        look_at(camera, 0.0, 0.0, 0.0);
        return;
    }
    if key_pressed("left") { around -= 30.0 * dt; }
    if key_pressed("right") { around += 30.0 * dt; }
    if key_pressed("up") { height = (height + 12.0 * dt).min(90.0); }
    if key_pressed("down") { height = (height - 12.0 * dt).max(3.0); }
    let a = (around + 74.0) * 0.0174533;
    set_translation(camera, sin(a) * 78.0, height, cos(a) * 78.0);
    look_at(camera, 0.0, 0.0, 0.0);
}

fn follow(camera, who, dt) {
    let at = get_translation(who);
    let to = [at[0] + 3.0, at[1] + 1.7, at[2] + 4.2];
    if eye == () || abs(eye[0] - to[0]) > 30.0 { eye = to; }
    let soft = 1.0 - exp(-4.0 * dt);
    for i in 0..3 { eye[i] += (to[i] - eye[i]) * soft; }
    set_translation(camera, eye[0], eye[1], eye[2]);
    look_at(camera, at[0] + 0.3, at[1] + 1.0, at[2]);
}
