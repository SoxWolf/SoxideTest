// F lights the fire, the arrows aim the hose, Space sprays. G lifts the gate
// of the basin, T opens its tap, Y its drain. V turns the wind on, P rain.
// R starts over.

const AIM_SPEED = 55.0;
const GATE_SPEED = 1.6;
const GATE_SHUT = 0.8;
const GATE_OPEN = 2.6;
const WIND = 5.0;
const RAIN = 1.0;

let yaw = -44.0;
let pitch = 100.0;
let gate_open = false;
let tap = false;
let drain = false;
let windy = false;
let rainy = false;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("F: light the fire   Arrows: aim   Space: hose   V: wind   P: rain   R: start over",
                 28.0, "bottom", 0.0, -76.0, 1700.0, 40.0);
    ui_add_label("G: basin gate   T: tap   Y: drain",
                 28.0, "bottom", 0.0, -36.0, 1700.0, 40.0);
}

fn update(dt) {
    if key_just_pressed("r") {
        gate_open = false;
        tap = false;
        drain = false;
        windy = false;
        rainy = false;
        load_scene("scenes/fluids.soxscene");
        return;
    }

    if key_just_pressed("f") { ignite_at(4.9, 1.0, -0.7, 0.4); }

    if key_pressed("left") { yaw += AIM_SPEED * dt; }
    if key_pressed("right") { yaw -= AIM_SPEED * dt; }
    if key_pressed("up") { pitch += AIM_SPEED * dt; }
    if key_pressed("down") { pitch -= AIM_SPEED * dt; }
    yaw = yaw.max(-110.0).min(-10.0);
    pitch = pitch.max(50.0).min(130.0);
    let hose = find_by_name("hose");
    set_euler(hose, pitch, yaw, 0.0);
    set_liquid_tap(hose, key_pressed("space"));

    if key_just_pressed("g") { gate_open = !gate_open; }
    let gate = find_by_name("gate");
    let at = get_translation(gate);
    let step = if gate_open { GATE_SPEED * dt } else { -GATE_SPEED * dt };
    set_translation(gate, at[0], (at[1] + step).max(GATE_SHUT).min(GATE_OPEN), at[2]);

    if key_just_pressed("t") {
        tap = !tap;
        set_liquid_tap(find_by_name("basin tap"), tap);
    }
    if key_just_pressed("y") {
        drain = !drain;
        set_liquid_tap(find_by_name("drain"), drain);
    }

    if key_just_pressed("v") {
        windy = !windy;
        set_fire_wind(if windy { WIND } else { 0.0 }, 0.0, 0.0);
    }
    if key_just_pressed("p") {
        rainy = !rainy;
        set_fire_rain(if rainy { RAIN } else { 0.0 });
    }
}
