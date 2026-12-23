// F lights the fire, the arrows aim the hose, Space sprays. G lifts the gate
// of the basin, T opens its tap, Y its drain. V turns the wind on, P rain.
// C looks into the house: H sets fire to its crates, O slides the door, U the
// hatch in the roof, N runs the smoke machine.
// R starts over.

const AIM_SPEED = 55.0;
const GATE_SPEED = 1.6;
const GATE_SHUT = 0.8;
const GATE_OPEN = 2.6;
const WIND = 5.0;
const RAIN = 1.0;
const SLIDE_SPEED = 1.5;
const DOOR_SHUT = -9.0;
const DOOR_OPEN = -7.75;
const HATCH_SHUT = 2.6;
const HATCH_OPEN = 1.0;
// Position and pitch.
const VIEW_YARD = [0.4, 5.4, 9.2, -24.0];
const VIEW_HOUSE = [0.0, 1.9, -1.2, -2.0];
const VIEW_SECONDS = 0.25;

let yaw = -44.0;
let pitch = 100.0;
let gate_open = false;
let tap = false;
let drain = false;
let windy = false;
let rainy = false;
let door_open = false;
let hatch_open = false;
let smoking = false;
let at_house = false;

fn toward(from, to, step) {
    from + (to - from).max(-step).min(step)
}

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("F: light the fire   Arrows: aim   Space: hose   V: wind   P: rain   R: start over",
                 28.0, "bottom", 0.0, -116.0, 1700.0, 40.0);
    ui_add_label("G: basin gate   T: tap   Y: drain",
                 28.0, "bottom", 0.0, -76.0, 1700.0, 40.0);
    ui_add_label("C: look into the house   H: light it   O: door   U: roof hatch   N: smoke machine",
                 28.0, "bottom", 0.0, -36.0, 1700.0, 40.0);
}

fn update(dt) {
    if key_just_pressed("r") {
        gate_open = false;
        tap = false;
        drain = false;
        windy = false;
        rainy = false;
        door_open = false;
        hatch_open = false;
        smoking = false;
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

    if key_just_pressed("c") { at_house = !at_house; }
    let view = if at_house { VIEW_HOUSE } else { VIEW_YARD };
    let camera = find_by_name("camera");
    let eye = get_translation(camera);
    let share = 1.0 - (-dt / VIEW_SECONDS).exp();
    set_translation(camera, eye[0] + (view[0] - eye[0]) * share,
                    eye[1] + (view[1] - eye[1]) * share,
                    eye[2] + (view[2] - eye[2]) * share);
    let tilt = get_euler(camera)[0];
    set_euler(camera, tilt + (view[3] - tilt) * share, 0.0, 0.0);

    if key_just_pressed("h") { ignite_at(-2.55, 0.9, -9.4, 0.4); }
    if key_just_pressed("n") {
        smoking = !smoking;
        set_gas_emitter(find_by_name("smoke machine nozzle"), smoking);
    }
    if key_just_pressed("o") { door_open = !door_open; }
    let door = find_by_name("door");
    let at = get_translation(door);
    let to = if door_open { DOOR_OPEN } else { DOOR_SHUT };
    set_translation(door, at[0], at[1], toward(at[2], to, SLIDE_SPEED * dt));
    if key_just_pressed("u") { hatch_open = !hatch_open; }
    let hatch = find_by_name("hatch");
    let at = get_translation(hatch);
    let to = if hatch_open { HATCH_OPEN } else { HATCH_SHUT };
    set_translation(hatch, toward(at[0], to, SLIDE_SPEED * dt), at[1], at[2]);
}
