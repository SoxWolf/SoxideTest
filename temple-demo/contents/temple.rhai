// A temple of 50 million triangles, all of them real shape. 1 to 5 fly to a
// view. T shows the triangles, V switches virtual geometry off: then every
// triangle of every stone is drawn. WASD fly, Shift faster, Q and E down and
// up, arrows or the right mouse button look around.

const TOTAL = 50.0; // millions, `tools/make_temple.py` tells
const VIEWS = [
    [[15.5, 3.2, 17.0], [-3.0, 3.6, -6.0]],
    [[-15.6, 1.45, 2.6], [-12.6, 1.05, 0.0]],
    [[-0.6, 3.9, 1.7], [2.9, 4.5, -2.6]],
    [[-1.4, 4.3, -4.2], [0.6, 6.0, -27.0]],
    [[-26.0, 17.0, 30.0], [2.0, 1.0, -10.0]],
];
const TRAVEL = 2.6; // seconds from one view to the next

let eye = [15.5, 3.2, 17.0];
let yaw = 0.0;
let pitch = 0.0;
let way = ();
let mouse = [0.0, 0.0];
let frame = 1.0 / 60.0;
let told = 0.0;

fn start() {
    aim!(VIEWS[0]);
    ui_reference_height(1080.0);
    ui_clear();
    ui_add_label("", 30.0, "top", 0.0, 34.0, 1700.0, 44.0);
    ui_name_last("counts");
    ui_add_label("1-5: views    T: show the triangles    V: virtual geometry on / off    WASD, Q, E: fly    Arrows or right mouse button: look", 26.0, "bottom", 0.0, -34.0, 1800.0, 40.0);
}

fn update(dt) {
    for i in 0..VIEWS.len() {
        if key_just_pressed(`${i + 1}`) { way = #{ from: [eye, [yaw, pitch]], to: VIEWS[i], at: 0.0 }; }
    }
    if key_just_pressed("t") { set_graphics("show_triangles", !get_graphics("show_triangles")); }
    if key_just_pressed("v") { set_graphics("virtual_geometry", !get_graphics("virtual_geometry")); }
    if way == () { fly!(dt); } else { travel!(dt); }
    let camera = find_by_name("camera");
    set_translation(camera, eye[0], eye[1], eye[2]);
    let ahead = direction(yaw, pitch);
    look_at(camera, eye[0] + ahead[0], eye[1] + ahead[1], eye[2] + ahead[2]);

    frame += (dt - frame) * 0.05;
    told -= dt;
    if told <= 0.0 {
        told = 0.25;
        let drawn = (drawn_triangles() / 10000.0).round() / 100.0;
        let on = if get_graphics("virtual_geometry") { "Virtual geometry" } else { "Every triangle, near and far" };
        ui_set_text("counts", `${on}:  ${drawn} million triangles drawn of ${TOTAL.to_int()} in the scene     ${(1.0 / frame).round().to_int()} frames a second`);
    }
}

fn direction(yaw, pitch) {
    let a = yaw.to_radians();
    let b = pitch.to_radians();
    [-sin(a) * cos(b), sin(b), -cos(a) * cos(b)]
}

// Where one looks from the first point of a view to its second.
fn angles(view) {
    let d = [view[1][0] - view[0][0], view[1][1] - view[0][1], view[1][2] - view[0][2]];
    [atan(-d[0], -d[2]).to_degrees(), atan(d[1], hypot(d[0], d[2])).to_degrees()]
}

fn aim(view) {
    let to = angles(view);
    eye = view[0];
    yaw = to[0];
    pitch = to[1];
}

fn travel(dt) {
    way.at += dt / TRAVEL;
    if way.at >= 1.0 { aim!(way.to); way = (); return; }
    let t = way.at * way.at * (3.0 - 2.0 * way.at);
    let to = angles(way.to);
    let from = way.from;
    // Over what stands between, and the short way round.
    let turn = (to[0] - from[1][0] + 540.0) % 360.0 - 180.0;
    let far = hypot(way.to[0][0] - from[0][0], way.to[0][2] - from[0][2]);
    for i in 0..3 { eye[i] = from[0][i] + (way.to[0][i] - from[0][i]) * t; }
    eye[1] += sin(t * 3.14159) * far * 0.09;
    yaw = from[1][0] + turn * t;
    pitch = from[1][1] + (to[1] - from[1][1]) * t;
}

fn fly(dt) {
    yaw += axis("right", "left") * 80.0 * dt;
    pitch += axis("down", "up") * 50.0 * dt;
    let now = mouse_position();
    if mouse_pressed("right") && !mouse_just_pressed("right") {
        yaw -= (now[0] - mouse[0]) * 0.2;
        pitch -= (now[1] - mouse[1]) * 0.2;
    }
    mouse = now;
    pitch = pitch.max(-85.0).min(85.0);
    let ahead = direction(yaw, pitch);
    let a = yaw.to_radians();
    let step = dt * if key_pressed("shift") { 16.0 } else { 3.5 };
    let f = axis("s", "w") * step;
    let s = axis("a", "d") * step;
    eye = [
        eye[0] + ahead[0] * f + cos(a) * s,
        (eye[1] + ahead[1] * f + axis("q", "e") * step).max(0.5),
        eye[2] + ahead[2] * f - sin(a) * s,
    ];
}

fn axis(less, more) {
    (if key_pressed(more) { 1.0 } else { 0.0 }) - (if key_pressed(less) { 1.0 } else { 0.0 })
}
