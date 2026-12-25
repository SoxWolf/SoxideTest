// Three to look at, 1, 2 and 3. H: the girl's next hairstyle, V: more or less
// wind, G: the horse gallops around its ring, or stops, B: hair and coats off
// and on. Arrows: around and higher, W and S: closer and farther.

const STYLES = ["loose", "ringlets", "pony", "bob"];
const STYLE_NAMES = ["loose", "ringlets", "pony tail", "bob"];
const WINDS = [0.0, 4.0, 14.0];
const WIND_NAMES = ["calm", "breeze", "storm"];
const WHO = ["girl", "horse", "cow"];
// What the camera looks at: height and how far ahead of the feet, distance,
// the side it starts from, its height above that.
const VIEWS = [
    [1.50, 0.0, 1.05, 24.0, 0.06],
    [1.40, 0.35, 4.0, 62.0, 0.25],
    [1.02, 0.30, 3.6, 34.0, 0.25],
];
// The ring: its middle, its radius and a full gallop, meters and seconds.
const RING = [-8.5, 6.0, 7.0];
const GALLOP = 6.0;
const AT_GALLOP = 7.5;
const AT_WALK = 1.3;
const SIZE = 1.16;

let who = 0;
let style = 0;
let wind = 1;
let bare = false;
let worn = [];
let around = 0.0;
let rise = 0.0;
let near = 1.0;
let running = false;
let speed = 0.0;
let angle = -90.0;
let clip = "stand";

fn start() {
    for name in WHO { worn.push(hair(find_by_name(name))); }
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("1 2 3: girl, horse, cow    H: hairstyle    V: wind    G: gallop    B: hair off / on    Arrows: around    W S: closer, farther",
                 28.0, "bottom", 0.0, -36.0, 1800.0, 40.0);
    ui_add_label("", 28.0, "top", 0.0, 36.0, 1700.0, 40.0);
    ui_name_last("state");
    tell!();
}

fn update(dt) {
    for i in 0..3 {
        if key_just_pressed(`${i + 1}`) { who = i; around = 0.0; rise = 0.0; near = 1.0; }
    }
    if key_just_pressed("h") {
        style = (style + 1) % STYLES.len();
        worn[0] = [`hair/${STYLES[style]}.soxhair`];
        dress!();
    }
    if key_just_pressed("b") { bare = !bare; dress!(); }
    if key_just_pressed("v") {
        wind = (wind + 1) % WINDS.len();
        set_wind_speed(find_by_name("breeze"), WINDS[wind]);
        tell!();
    }
    if key_just_pressed("g") { running = !running; }
    ride!(dt);
    look!(dt);
}

fn dress() {
    for i in 0..3 { set_hair(find_by_name(WHO[i]), if bare { [] } else { worn[i] }); }
    tell!();
}

fn tell() {
    ui_set_text("state", `Hair: ${if bare { "none" } else { STYLE_NAMES[style] }}     Wind: ${WIND_NAMES[wind]}`);
}

// The horse on its ring: it walks first and last.
fn ride(dt) {
    let to = if running { GALLOP } else { 0.0 };
    if speed == to && speed == 0.0 { return; }
    speed += (to - speed).max(-3.0 * dt).min(2.5 * dt);
    angle -= (speed * dt / RING[2]).to_degrees();
    let horse = find_by_name("horse");
    let now = if speed > 2.4 { "gallop" } else if speed > 0.0 { "walk" } else { "stand" };
    if now != clip { clip = now; anim_play(horse, clip); }
    let own = if clip == "gallop" { AT_GALLOP } else { AT_WALK };
    anim_speed(horse, if clip == "stand" { 1.0 } else { (speed / own / SIZE).max(0.55) });
    let a = angle.to_radians();
    let x = RING[0] + cos(a) * RING[2];
    let z = RING[1] + sin(a) * RING[2];
    let ground = raycast(x, 30.0, z, 0.0, -1.0, 0.0, 60.0);
    set_translation(horse, x, if ground == () { 0.0 } else { 30.0 - ground.distance }, z);
    // Its meshes look along +Z.
    set_euler(horse, 0.0, 180.0 - angle, 0.0);
}

fn look(dt) {
    if key_pressed("left") { around -= 60.0 * dt; }
    if key_pressed("right") { around += 60.0 * dt; }
    if key_pressed("up") { rise = (rise + dt).min(2.0); }
    if key_pressed("down") { rise = (rise - dt).max(-0.8); }
    if key_pressed("w") { near = (near * exp(-dt)).max(0.35); }
    if key_pressed("s") { near = (near * exp(dt)).min(5.0); }
    let seen = find_by_name(WHO[who]);
    let at = get_translation(seen);
    let back = get_forward(seen);
    let view = VIEWS[who];
    // Forward is -Z, but whoever stands here looks along +Z.
    let x = at[0] - back[0] * view[1];
    let y = at[1] + view[0];
    let z = at[2] - back[2] * view[1];
    let a = atan(-back[0], -back[2]) + (view[3] + around).to_radians();
    let far = view[2] * near;
    let camera = find_by_name("camera");
    set_translation(camera, x + sin(a) * far, y + (view[4] + rise) * far, z + cos(a) * far);
    look_at(camera, x, y, z);
}
