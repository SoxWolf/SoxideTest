// A scrapyard full of physics. The crane lifts iron with its magnet and drops
// it in the chute, two belts carry it back to the heap. It works by itself
// until you take it over.

const VIEWS = [            // where one stands, and the way one looks
    [[4.6, 5.4, 17.5], 13.5, -11.0],
    [[-2.2, 4.4, 4.2], 32.0, -18.0],
    [[5.6, 6.4, 2.6], 66.0, -26.0],
    [[4.6, 3.6, 0.6], -46.0, -3.0],
    [[7.0, 2.3, 14.0], -26.0, -3.0],
    [[3.7, 1.75, 7.9], 0.0, -15.0],
];
const RAILS = -3.0;         // the middle of the crane
const LOW = 0.45;           // the magnet's middle, over the ground
const CARRY = 5.0;
const WINCH = 8.0;
const HOOK = 1.42;          // from the magnet's middle up to the cable
const CHUTE = [-8.0, 5.7];
const HEAP = [1.4, -3.4];
const BELTS = ["belt 1", "belt 2"];
const FIELDS = [["floating", "drift"], ["whirlwind"], []];
const WAYS = ["Things float", "Things whirl", "Things weigh again"];
const KINDS = ["drum red", "drum blue", "cone", "tyre", "rim", "bucket", "chair", "gas bottle", "pipe", "crate"];
const IRON = ["drum red", "drum blue", "rim", "bucket", "chair", "gas bottle", "pipe"];
const LOAD = 200;           // pieces a lorry brings
const MOST = 6000;

let eye = [4.6, 5.4, 17.5];
let yaw = 13.5;
let pitch = -11.0;
let mouse = [0.0, 0.0];
let clock = 0.0;
let frame = 1.0 / 60.0;
let told = 0.0;
let dice = 7;

let iron = [];              // what the crane looks for
let made = 0;
let coming = 0;             // pieces of a lorry that are still to fall
let balls = [];
let flying = [];            // balls the physics has not seen yet

let crane = [-3.0, 5.0, 1.0];
let going = [0.0, 0.0, 0.0];
let swing = [0.0, 0.0];     // of the magnet, along x and z
let swinging = [0.0, 0.0];
let holding = false;
let alone = true;
let step = "seek";
let since = 0.0;
let goal = [1.4, -3.4];

let belts_run = true;
let travel = 0.0;
let fan_on = true;
let blades = 0.0;
let blade_speed = 9.0;
let way = 0;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("", 28.0, "top", 0.0, 30.0, 1700.0, 40.0);
    ui_name_last("counts");
    ui_add_label("+", 34.0, "center", 0.0, 0.0, 40.0, 40.0);
    ui_add_label("Left button: steel ball    G: blast    C: cut a tarp    J: a lorry load of scrap    V: separator    F: fan    B: belts", 24.0, "bottom", 0.0, -66.0, 1880.0, 36.0);
    ui_add_label("1-6: views    WASD, Q, E: fly    Right button: look    Arrows, I, K: crane    Space: magnet    O: crane works alone    R: again", 24.0, "bottom", 0.0, -30.0, 1880.0, 36.0);

    for i in 0..34 { scrap!(any!(KINDS), HEAP[0] + between!(-1.3, 1.6), 0.5 + 0.13 * i, HEAP[1] + between!(-1.4, 1.2)); }
    for i in 0..9 { scrap!(any!(IRON), -8.0 + between!(-0.2, 0.2), 2.7, 4.9 - 0.85 * i); }
    for i in 0..7 { scrap!(any!(KINDS), -7.8 + 0.9 * i, 1.7, -3.3 + between!(-0.2, 0.2)); }
    // The separator holds a little of everything.
    for i in 0..22 {
        let a = 2.4 * i;
        let r = 0.7 + 0.075 * i;
        scrap!(KINDS[i % KINDS.len()], 11.0 + cos(a) * r, 1.4 + 0.18 * i, -6.0 + sin(a) * r);
    }
}

fn update(dt) {
    clock += dt;
    if key_just_pressed("r") { load_scene("scenes/scrapyard.soxscene"); return; }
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

    shoot!(ahead);
    if key_just_pressed("g") {
        let seen = raycast(eye[0], eye[1], eye[2], ahead[0], ahead[1], ahead[2], 90.0);
        if seen != () { let p = seen.point; explosion(p[0], p[1] + 0.2, p[2], 5.0, 260.0, 9.0); }
    }
    if key_just_pressed("c") {
        let a = direction(yaw + 14.0, pitch + 4.0);
        let b = direction(yaw - 14.0, pitch - 4.0);
        let far = [[eye[0] + a[0] * 60.0, eye[1] + a[1] * 60.0, eye[2] + a[2] * 60.0], [eye[0] + b[0] * 60.0, eye[1] + b[1] * 60.0, eye[2] + b[2] * 60.0]];
        for tarp in ["tarp 1", "tarp 2"] { cloth_cut(find_by_name(tarp), eye, far[0], far[1]); }
    }
    if key_just_pressed("j") && made + coming + LOAD <= MOST { coming += LOAD; }
    for i in 0..min(coming, 12) {
        scrap!(any!(KINDS), between!(-1.0, 6.0), 7.0 + 0.55 * (i / 3).to_float(), between!(1.0, 7.0));
        coming -= 1;
    }

    machines!(dt);
    steer_crane!(dt);

    frame += (dt - frame) * 0.05;
    told -= dt;
    if told <= 0.0 {
        told = 0.2;
        let who = if alone { "The crane works alone" } else { "You steer the crane" };
        ui_set_text("counts", `${made + 36} loose things     ${WAYS[way]}     ${who}     ${(1.0 / frame).round().to_int()} frames a second`);
    }
}

// --- Things ------------------------------------------------------------------

fn chance() {
    dice = (dice * 48271) % 2147483647;
    dice.to_float() / 2147483647.0
}

fn between(low, high) { low + (high - low) * chance!() }

fn any(names) { names[(chance!() * names.len()).to_int().min(names.len() - 1)] }

fn scrap(kind, x, y, z) {
    let e = spawn_entity(`entities/${kind}.soxentity`, x, y, z);
    set_euler(e, between!(-180.0, 180.0), between!(-80.0, 80.0), between!(-180.0, 180.0));
    made += 1;
    if IRON.contains(kind) { iron.push(e); }
    e
}

fn shoot(ahead) {
    // A ball flies once the physics has seen it.
    flying = flying.filter(|b| !physics_set_linvel(b.entity, b.way[0] * 34.0, b.way[1] * 34.0, b.way[2] * 34.0));
    if mouse_just_pressed("left") {
        let ball = spawn_entity("entities/steel ball.soxentity", eye[0] + ahead[0], eye[1] + ahead[1], eye[2] + ahead[2]);
        flying.push(#{ entity: ball, way: ahead });
        balls.push(ball);
        if balls.len() > 40 { despawn(balls.shift()); }
    }
}

// --- Machines ------------------------------------------------------------------

fn machines(dt) {
    if key_just_pressed("b") {
        belts_run = !belts_run;
        for name in BELTS { field_switch(find_by_name(name), belts_run); }
    }
    if belts_run { travel = (travel + 1.1 * dt / 1.2) % 1.0; }
    for name in BELTS { set_shader_value(find_by_name(name), "travel", travel); }

    if key_just_pressed("f") {
        fan_on = !fan_on;
        field_switch(find_by_name("wind"), fan_on);
    }
    blade_speed += ((if fan_on { 1500.0 } else { 0.0 }) - blade_speed) * (1.0 - exp(-1.2 * dt));
    blades = (blades + blade_speed * dt) % 360.0;
    set_euler(find_by_name("fan blades"), blades, -90.0, 0.0);

    if key_just_pressed("v") {
        way = (way + 1) % FIELDS.len();
        for i in 0..FIELDS.len() { for name in FIELDS[i] { field_switch(find_by_name(name), i == way); } }
    }
}

// --- The crane -------------------------------------------------------------------

fn steer_crane(dt) {
    let ask = [axis("left", "right"), axis("k", "i"), axis("up", "down")];
    if ask[0] != 0.0 || ask[1] != 0.0 || ask[2] != 0.0 { alone = false; }
    if key_just_pressed("space") { alone = false; hold!(!holding); }
    if key_just_pressed("o") { alone = true; next!("lift"); }
    if alone { ask = work!(dt); }

    let fast = [2.6, 2.2, 2.6];
    let before = [going[0], going[1], going[2]];
    for k in 0..3 {
        let change = ask[k] * fast[k] - going[k];
        let most = 3.0 * dt;
        going[k] += change.max(-most).min(most);
        crane[k] += going[k] * dt;
    }
    let low = [RAILS - 7.6, LOW, -8.0];
    let high = [RAILS + 7.6, 5.4, 7.6];
    for k in 0..3 {
        let kept = crane[k].max(low[k]).min(high[k]);
        if kept != crane[k] { going[k] = 0.0; crane[k] = kept; }
    }

    // The magnet hangs from the trolley and lags behind it.
    let long = (WINCH - crane[1]).max(1.0);
    if dt > 0.0 {
        for k in 0..2 {
            let push = (going[2 * k] - before[2 * k]) / dt;
            swinging[k] += (-9.81 * sin(swing[k]) - push * cos(swing[k]) - 0.5 * long * swinging[k]) / long * dt;
            swing[k] = (swing[k] + swinging[k] * dt).max(-0.5).min(0.5);
        }
    }
    let x = crane[0] + long * sin(swing[0]);
    let z = crane[2] + long * sin(swing[1]);
    let y = WINCH - long * cos(swing[0]) * cos(swing[1]);
    let magnet = find_by_name("magnet");
    set_translation(magnet, x, y, z);
    set_euler(magnet, -swing[1].to_degrees(), 0.0, swing[0].to_degrees());
    set_translation(find_by_name("gantry"), RAILS, 0.0, crane[2]);
    set_translation(find_by_name("trolley"), crane[0], 7.6, crane[2]);
    let cable = find_by_name("cable");
    set_translation(cable, crane[0], WINCH, crane[2]);
    set_euler(cable, -swing[1].to_degrees(), 0.0, swing[0].to_degrees());
    set_scale(cable, 1.0, (long - HOOK).max(0.05), 1.0);
}

fn hold(on) {
    holding = on;
    field_switch(find_by_name("magnet"), on);
}

fn next(name) {
    step = name;
    since = 0.0;
}

// One lift after the other: which way to go now.
fn work(dt) {
    since += dt;
    let to = [goal[0] - crane[0], goal[1] - crane[2]];
    let there = hypot(to[0], to[1]) < 0.15;
    if step == "seek" {
        goal = prey!();
        next!("go");
    } else if step == "go" {
        if there && since > 0.6 { next!("lower"); }
        return [near(to[0]), near(CARRY - crane[1]), near(to[1])];
    } else if step == "lower" {
        let below = raycast(crane[0], crane[1] - 0.25, crane[2], 0.0, -1.0, 0.0, 9.0);
        let gap = if below == () { crane[1] - LOW } else { below.distance };
        if gap < 0.12 || crane[1] <= LOW + 0.02 || since > 5.0 { hold!(true); next!("grab"); }
        return [near(to[0]), -(gap * 1.2).max(0.25).min(1.0), near(to[1])];
    } else if step == "grab" {
        if since > 0.7 { next!("lift"); }
    } else if step == "lift" {
        if crane[1] > CARRY - 0.1 {
            goal = [CHUTE[0], CHUTE[1]];
            next!(if holding { "carry" } else { "seek" });
        }
        return [0.0, 1.0, 0.0];
    } else if step == "carry" {
        if there && since > 1.8 && abs(swing[0]) + abs(swing[1]) < 0.08 { hold!(false); next!("drop"); }
        return [near(to[0]), near(CARRY - crane[1]), near(to[1])];
    } else if step == "drop" {
        if since > 0.8 { next!("seek"); }
    }
    [0.0, 0.0, 0.0]
}

fn near(far) { (far * 1.3).max(-1.0).min(1.0) }

// Some iron on the ground, the heap when there is none.
fn prey() {
    for i in 0..12 {
        if iron.is_empty() { break; }
        let k = (chance!() * iron.len()).to_int().min(iron.len() - 1);
        if !is_alive(iron[k]) { iron.remove(k); continue; }
        let at = get_translation(iron[k]);
        let on_belts = at[0] < -1.2 && at[2] < -2.2 || at[0] < -6.9 && at[0] > -9.1;
        let within = at[0] > RAILS - 7.0 && at[0] < RAILS + 7.0 && at[2] > -5.7 && at[2] < 7.0;
        if within && !on_belts && at[1] < 2.2 { return [at[0], at[2]]; }
    }
    [HEAP[0], HEAP[1]]
}

// --- The one who looks -------------------------------------------------------------

fn direction(yaw, pitch) {
    let a = yaw.to_radians();
    let b = pitch.to_radians();
    [-sin(a) * cos(b), sin(b), -cos(a) * cos(b)]
}

fn fly(dt) {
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
