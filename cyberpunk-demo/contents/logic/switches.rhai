// F1 to F9 switch one technology each, and M measures what each of them costs:
// some seconds with everything, then with one of them off, and so on.

// Seconds of each measurement, after as long a rest.
export let seconds = 2.5;

const PARTS = [
    ["rt_shadows", "Traced shadows"], ["stochastic_lights", "Thousands of lamps by rays"], ["gi", "Light that bounces"], ["rt_reflections", "Traced reflections"], ["virtual_geometry", "Detail piece by piece"],
    ["hair", "Single strands of hair"], ["rubble", "Chips and rubble"], ["fog", "Mist"], ["bloom", "Glow"],
];

let test = ();
let table = [];
let frame = 0.016;
let told = 0.0;
let shown = true;

fn start() {
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("", 24.0, "top", 0.0, 26.0, 1800.0, 34.0);
    ui_name_last("counts");
    ui_add_label("", 22.0, "left", 40.0, 0.0, 760.0, 460.0);
    ui_name_last("table");
    ui_add_label("1-8 views   9 flight   0 walk: WASD, Shift, Space, E car, right button look    Left button shot   G blast   T storm    F1-F9 one technology each   M measure them all   H hide this", 21.0, "bottom", 0.0, -28.0, 1880.0, 34.0);
    ui_name_last("keys");
}

fn update(dt) {
    frame += (dt - frame) * 0.06;
    if key_just_pressed("h") {
        shown = !shown;
        for name in ["counts", "table", "keys"] { ui_set_visible(name, shown); }
    }
    if key_just_pressed("t") { storm!(); }
    if test != () { measure!(dt); return; }
    for i in 0..PARTS.len() {
        if key_just_pressed(`f${i + 1}`) { set_graphics(PARTS[i][0], !get_graphics(PARTS[i][0])); list!(); }
    }
    if key_just_pressed("m") { begin!(); return; }
    told -= dt;
    if told <= 0.0 {
        told = 0.25;
        ui_set_text("counts", `${(1.0 / frame).round().to_int()} frames a second   ${tenths(frame * 1000.0)} ms    ${entities_with_tag("Citizen").len()} citizens   ${entities_with_tag("Vehicle").len()} cars    ${drawn_triangles() / 1000} thousand triangles    ${rubble_count()} chips`);
    }
}

fn tenths(x) { (x * 10.0).round() / 10.0 }

let stormy = false;
fn storm() {
    stormy = !stormy;
    set_weather(if stormy { "Storm" } else { "Rain" }, 4.0);
}

fn list() {
    let text = "";
    for i in 0..PARTS.len() { text += `F${i + 1}  ${PARTS[i][1]}: ${if get_graphics(PARTS[i][0]) { "on" } else { "off" }}\n`; }
    ui_set_text("table", text);
}

// --- What each of them costs --------------------------------------------------------

fn begin() {
    let was = [];
    for p in PARTS { was.push(get_graphics(p[0])); set_graphics(p[0], true); }
    test = #{ step: 0, clock: 0.0, sum: 0.0, frames: 0, was: was, vsync: get_graphics("vsync"), scaled: get_graphics("dynamic_resolution") };
    set_graphics("vsync", false);
    set_graphics("dynamic_resolution", false);
    table = [];
    ui_set_text("table", "Measuring: leave the camera where it is");
}

fn measure(dt) {
    test.clock += dt;
    if test.clock > seconds { test.sum += dt; test.frames += 1; }
    if test.clock < seconds * 2.0 { return; }
    table.push(test.sum / test.frames * 1000.0);
    // Step 0 has everything on, step k is without part k.
    if test.step > 0 { set_graphics(PARTS[test.step - 1][0], true); }
    test.step += 1;
    test.clock = 0.0;
    test.sum = 0.0;
    test.frames = 0;
    if test.step <= PARTS.len() { set_graphics(PARTS[test.step - 1][0], false); }
    report!();
    if test.step <= PARTS.len() { return; }
    for i in 0..PARTS.len() { set_graphics(PARTS[i][0], test.was[i]); }
    set_graphics("vsync", test.vsync);
    set_graphics("dynamic_resolution", test.scaled);
    test = ();
    log(report!());
}

fn report() {
    let all = table[0];
    let text = `Everything on: ${tenths(all)} ms, ${(1000.0 / all).round().to_int()} frames a second\n`;
    for i in 1..table.len() { text += `${PARTS[i - 1][1]}: ${tenths(all - table[i])} ms\n`; }
    ui_set_text("table", text);
    text
}
