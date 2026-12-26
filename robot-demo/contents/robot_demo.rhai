// A robot and a cow that walk by themselves. WASD: where it goes, as you see
// it, Shift faster. 1 the robot, 2 the cow. T: it follows the course alone.
// Left mouse button: throw a ball at the one you lead. Space: a shove from the
// side. N: with what it has learned, or without. M: a dozen more robots.
// Arrows or the right mouse button: look around, Z X: closer,
// farther. R: start over.

const COURSE = [[-6.0, 5.5], [11.8, 5.5], [13.2, 2.4], [11.4, -0.5], [2.4, -0.2], [0.5, -0.8], [-1.3, -0.2], [-3.1, -0.8], [-5.2, -0.4], [-10.6, 0.6], [-11.4, 3.6]];
const MEADOW = [[23.0, -4.0], [30.0, -2.0], [31.0, 5.0], [24.0, 9.0]];
const WALKERS = [
    #{ name: "robot", brain: "robot", slow: 0.6, fast: 1.5, far: 3.0, height: 0.55 },
    #{ name: "cow", brain: "cow", slow: 0.8, fast: 1.4, far: 6.2, height: 1.05 },
];
const SHOVE = 1.6;       // metres a second it gives the whole body
const THROW = 15.0;      // of a ball, metres a second
const ALONE = 6.0;       // seconds without a key until it walks alone again

let who = 0;
let yaw = -62.0;         // where the camera looks
let pitch = -14.0;
let zoom = 1.0;
let mouse = [0.0, 0.0];
let looked = 10.0;       // seconds since you last turned the camera
let eye = ();            // what it looks at
let tour = true;
let idle = 0.0;
let next = [0, 0];
let learned = true;
let side = 1.0;
let team = [];
let flying = [];         // balls the physics has not seen yet
let falls = 0;
let was = "";
let told = 0.0;
let frame = 1.0 / 60.0;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_panel("top", 0.0, 22.0, 1080.0, 52.0, 0.02, 0.03, 0.04, 0.5);
    ui_name_last("above");
    ui_add_panel("bottom", 0.0, -22.0, 1420.0, 88.0, 0.02, 0.03, 0.04, 0.5);
    ui_name_last("below");
    for panel in ["above", "below"] { ui_set_radius(panel, 12.0); }
    ui_add_label("", 28.0, "top", 0.0, 30.0, 1700.0, 40.0);
    ui_name_last("counts");
    ui_add_label("WASD: walk, Shift faster    1 robot, 2 cow    T: alone on the course    Left button: throw a ball    Space: shove    N: learned / rules only    M: a dozen more", 24.0, "bottom", 0.0, -64.0, 1880.0, 40.0);
    ui_add_label("Arrows or right button: look    Z X: closer, farther    R: again", 24.0, "bottom", 0.0, -30.0, 1880.0, 40.0);
}

fn update(dt) {
    if key_just_pressed("r") {
        load_scene("scenes/yard.soxscene");
        return;
    }
    if key_just_pressed("1") { who = 0; eye = (); falls = 0; }
    if key_just_pressed("2") { who = 1; eye = (); falls = 0; }
    if key_just_pressed("t") { tour = !tour; idle = 0.0; }
    let it = WALKERS[who];
    let body = find_by_name(it.name);
    let at = body_center(body);
    if at.is_empty() { return; }

    let speed = walk!(body, at, it, dt);
    others!(body);
    if key_just_pressed("m") { crowd!(); }
    if key_just_pressed("n") {
        learned = !learned;
        for w in WALKERS { body_set_brain(find_by_name(w.name), brain!(w)); }
        for r in team { body_set_brain(r.entity, brain!(WALKERS[0])); }
    }
    if key_just_pressed("space") {
        let a = yaw.to_radians();
        let push = SHOVE * side * body_mass(body);
        body_hit(body, at[0], at[1], at[2], cos(a) * push, 0.0, -sin(a) * push);
        side = -side;
    }

    let ahead = look!(at, it, dt);
    throw_balls!(ahead);

    let state = body_state(body);
    if state == "falling" && was != "falling" { falls += 1; }
    was = state;
    frame += (dt - frame) * 0.05;
    told -= dt;
    if told <= 0.0 {
        told = 0.2;
        let how = if learned { "walks as it has learned" } else { "walks by the rules alone" };
        let doing = if state == "balancing" { `${(speed * 10.0).round() / 10.0} m/s` } else { state };
        ui_set_text("counts", `The ${it.name} ${how}: ${doing}     fallen ${falls} times     robots: ${1 + team.len()}     ${(1.0 / frame).round().to_int()} frames a second`);
    }
}

fn brain(w) { if learned { `${w.brain}.soxbrain` } else { `${w.brain} rules.soxbrain` } }

// Sends it on its way; the speed it is told.
fn walk(body, at, it, dt) {
    let a = yaw.to_radians();
    let f = axis("s", "w");
    let s = axis("a", "d");
    idle += dt;
    if f != 0.0 || s != 0.0 { idle = 0.0; tour = false; }
    if f == 0.0 && s == 0.0 && !tour {
        body_go(body, 0.0, 0.0);
        if idle > ALONE { tour = true; }
        return 0.0;
    }
    if tour {
        let way = if who == 0 { COURSE } else { MEADOW };
        let to = way[next[who]];
        if hypot(to[0] - at[0], to[1] - at[2]) < 0.7 * it.height + 0.35 { next[who] = (next[who] + 1) % way.len(); }
        return head!(body, at, to, 0.5 * (it.slow + it.fast));
    }
    let v = if key_pressed("shift") { it.fast } else { it.slow };
    let long = hypot(f, s);
    let x = (-sin(a) * f + cos(a) * s) / long;
    let z = (-cos(a) * f - sin(a) * s) / long;
    body_go(body, x * v, z * v);
    v
}

fn head(body, at, to, v) {
    let d = [to[0] - at[0], to[1] - at[2]];
    let far = hypot(d[0], d[1]).max(0.01);
    body_go(body, d[0] / far * v, d[1] / far * v);
    v
}

// The one you do not lead goes its way.
fn others(body) {
    for i in 0..WALKERS.len() {
        if i == who { continue; }
        let it = WALKERS[i];
        let e = find_by_name(it.name);
        let at = body_center(e);
        if at.is_empty() { continue; }
        let way = if i == 0 { COURSE } else { MEADOW };
        let to = way[next[i]];
        if hypot(to[0] - at[0], to[1] - at[2]) < 0.7 * it.height + 0.35 { next[i] = (next[i] + 1) % way.len(); }
        head!(e, at, to, 0.5 * (it.slow + it.fast));
    }
    for i in 0..team.len() {
        let r = team[i];
        let at = body_center(r.entity);
        if at.is_empty() { continue; }
        let to = [COURSE[r.next][0], COURSE[r.next][1] + r.aside];
        if hypot(to[0] - at[0], to[1] - at[2]) < 0.8 { team[i].next = (r.next + 1) % COURSE.len(); }
        head!(r.entity, at, to, r.speed);
    }
}

fn crowd() {
    if !team.is_empty() {
        for r in team { despawn(r.entity); }
        team = [];
        return;
    }
    for i in 0..12 {
        let x = -13.6 + 1.6 * (i % 4);
        let z = 1.2 - 1.3 * (i / 4);
        let e = spawn_entity("entities/robot.soxentity", x, 0.0, z);
        body_set_brain(e, brain!(WALKERS[0]));
        team.push(#{ entity: e, next: 0, aside: 0.45 * ((i % 3) - 1), speed: 0.7 + 0.06 * i });
    }
}

// The camera follows, and comes round behind while you do not turn it.
fn look(at, it, dt) {
    let turn = axis("right", "left") * 80.0 * dt;
    let tilt = axis("down", "up") * 45.0 * dt;
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        turn -= (now[0] - mouse[0]) * 0.2;
        tilt -= (now[1] - mouse[1]) * 0.2;
    }
    mouse = now;
    looked = if turn != 0.0 || tilt != 0.0 { 0.0 } else { looked + dt };
    zoom = (zoom * exp(axis("z", "x") * dt)).max(0.45).min(3.0);
    let to = [at[0], at[1] - 0.2 * it.height, at[2]];
    let before = eye;
    if eye == () { eye = to; before = to; }
    let k = 1.0 - exp(-6.0 * dt);
    eye = [eye[0] + (to[0] - eye[0]) * k, eye[1] + (to[1] - eye[1]) * k * 0.5, eye[2] + (to[2] - eye[2]) * k];
    let v = [(eye[0] - before[0]) / dt.max(0.001), (eye[2] - before[2]) / dt.max(0.001)];
    if looked > 2.0 && hypot(v[0], v[1]) > 0.25 {
        // Not straight behind: from there one does not see the legs.
        let wish = atan(-v[0], -v[1]).to_degrees() + 38.0;
        let off = wish - yaw;
        off -= 360.0 * ((off / 360.0).round());
        yaw += off * (1.0 - exp(-0.7 * dt));
    }
    yaw += turn;
    pitch = (pitch + tilt).max(-70.0).min(8.0);
    let ahead = direction(yaw, pitch);
    let far = it.far * zoom;
    let from = [eye[0] - ahead[0] * far, (eye[1] - ahead[1] * far).max(0.25), eye[2] - ahead[2] * far];
    let camera = find_by_name("camera");
    set_translation(camera, from[0], from[1], from[2]);
    look_at(camera, eye[0], eye[1], eye[2]);
    #{ from: from, way: ahead }
}

fn throw_balls(view) {
    // They fly once the physics has seen them.
    for b in flying { physics_set_linvel(b.entity, b.way[0] * THROW, b.way[1] * THROW + 0.6, b.way[2] * THROW); }
    flying = [];
    if mouse_just_pressed("left") {
        let way = view.way;
        let f = view.from;
        let e = spawn_entity("entities/ball.soxentity", f[0] + way[0] * 0.6, f[1] + way[1] * 0.6 - 0.1, f[2] + way[2] * 0.6);
        flying.push(#{ entity: e, way: way });
    }
}

fn direction(yaw, pitch) {
    let a = yaw.to_radians();
    let b = pitch.to_radians();
    [-sin(a) * cos(b), sin(b), -cos(a) * cos(b)]
}

fn axis(less, more) {
    let v = 0.0;
    if key_pressed(more) { v += 1.0; }
    if key_pressed(less) { v -= 1.0; }
    v
}
