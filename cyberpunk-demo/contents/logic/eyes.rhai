// On the camera: 0 follows you, 1 to 8 are views of the district, 9 flies
// through it. While you look on from outside, the heroine stands still.

// Seconds one part of the flight takes.
export let pace = 5.0;

// From where, and to what.
const VIEWS = [
    [[3.6, 2.1, 47.0], [-2.4, 7.5, -40.0]], [[-14.2, 3.1, 6.9], [-31.0, 7.8, -12.0]], [[5.9, 1.7, 4.6], [17.0, 1.7, -0.4]], [[-1.2, 0.75, -20.0], [2.8, 3.0, -70.0]],
    [[1.0, 40.0, 70.0], [-6.0, 4.0, -12.0]], [[-6.0, 34.0, 20.0], [4.0, 30.0, -90.0]], [[-19.5, 1.1, 7.0], [-28.0, 6.6, -8.5]], [[10.4, 3.2, 30.6], [-9.0, 6.0, 46.0]],
];
const FLIGHT = [[4.0, 2.2, 66.0], [2.5, 3.0, 30.0], [-4.0, 5.0, 10.0], [-16.0, 6.0, 3.0], [-39.0, 9.0, -1.0], [-37.0, 12.0, -20.0], [-12.0, 12.0, -14.0], [4.0, 21.0, -40.0], [0.0, 30.0, -84.0],
                [28.0, 44.0, -60.0], [40.0, 62.0, 0.0], [20.0, 40.0, 60.0]];
const AIMS = [[0.0, 5.0, 0.0], [-3.0, 6.0, -30.0], [-20.0, 7.0, -6.0], [-29.0, 9.0, -8.0], [-28.0, 9.0, -8.0], [-26.0, 8.0, -7.0], [10.0, 6.0, -16.0], [0.0, 14.0, -80.0], [0.0, 60.0, -400.0],
              [-10.0, 10.0, 0.0], [-20.0, 5.0, -10.0], [0.0, 4.0, 20.0]];

let view = 1;
let flown = 0.0;
let mouse = false;

fn start() { set_off!(1); }

fn set_off(n) {
    view = n;
    flown = 0.0;
    let me = find_by_name("controls");
    if n == 0 { possess(me, find_by_name("Player")); } else { unpossess(me); }
    if n > 0 && n < 9 { stand!(VIEWS[n - 1][0], VIEWS[n - 1][1]); }
}

fn stand(eye, aim) {
    set_translation(me(), eye[0], eye[1], eye[2]);
    look_at(me(), aim[0], aim[1], aim[2]);
}

fn update(dt) {
    for n in 0..10 { if key_just_pressed(`${n}`) { set_off!(n); } }
    let held = view == 0 && mouse_pressed("right");
    if held != mouse {
        mouse = held;
        if held { add_input_context("look", 1); } else { remove_input_context("look"); }
        lock_mouse(held);
    }
    if view == 9 { fly!(dt); }
}

fn fly(dt) {
    flown += dt / pace;
    stand!(along!(FLIGHT, flown), along!(AIMS, flown));
}

// A smooth line through all the points, round and round.
fn along(points, t) {
    let n = points.len();
    let i = t.floor().to_int();
    let u = t - i;
    let a = points[(i + n - 1) % n];
    let b = points[i % n];
    let c = points[(i + 1) % n];
    let d = points[(i + 2) % n];
    let out = [];
    for k in 0..3 {
        out.push(0.5 * (2.0 * b[k] + (c[k] - a[k]) * u + (2.0 * a[k] - 5.0 * b[k] + 4.0 * c[k] - d[k]) * u * u + (3.0 * b[k] - a[k] - 3.0 * c[k] + d[k]) * u * u * u));
    }
    out
}
