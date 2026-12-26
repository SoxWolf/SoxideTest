// Cars with an engine, tyres and springs of their own, one queue around each
// block. They keep to the right, slow down for the corners and for whoever is
// in front. The drivers take turns: each looks at the road 20 times a second,
// whatever the frame rate.

export let cars = 26;
// Metres a second on the straight.
export let cruise = 11.0;

// A round of a block: a rectangle with round corners, driven clockwise.
const NEAR = 3.3;
const FAR = 76.7;
const LONG = 66.7;
const R = 7.0;
const KINDS = 7;
const LOOKS = 20.0; // a second

let queue = [];
let straight = [];
let round = 0.0;
let turn = 0;
let owed = 0.0;

fn start() {
    straight = [2.0 * (LONG - R), FAR - NEAR - 2.0 * R];
    round = 2.0 * (straight[0] + straight[1]) + 2.0 * PI() * R;
    for i in 0..cars {
        let side = if i % 2 == 0 { 1.0 } else { -1.0 };
        let s = round * (i / 2) / ((cars + 1) / 2) + 11.0 * (i % 2);
        let p = place!(s, side);
        let q = place!(s + 1.0, side);
        let car = spawn_entity(`entities/car ${i * 5 % KINDS + 1}.soxentity`, p[0], 0.64, p[1]);
        set_euler(car, 0.0, atan(p[0] - q[0], p[1] - q[1]).to_degrees(), 0.0);
        queue.push(#{ car: car, s: s, side: side, stuck: 0.0 });
    }
}

// Where the round is after `s` metres. `side` 1: the block at +X, -1: the
// other, which is the same turned by half.
fn place(s, side) {
    let t = s % round;
    if t < 0.0 { t += round; }
    let bend = PI() * R / 2.0;
    let p = [];
    // Down the avenue, out, back up the far street, in.
    let legs = [[NEAR, LONG - R, 0.0, -1.0, NEAR + R, -LONG + R], [NEAR + R, -LONG, 1.0, 0.0, FAR - R, -LONG + R],
                [FAR, -LONG + R, 0.0, 1.0, FAR - R, LONG - R], [FAR - R, LONG, -1.0, 0.0, NEAR + R, LONG - R]];
    for i in 0..4 {
        let leg = legs[i];
        let long = straight[i % 2];
        if t < long { p = [leg[0] + leg[2] * t, leg[1] + leg[3] * t]; break; }
        t -= long;
        if t < bend || i == 3 {
            // Around the middle of the corner.
            let start = [PI(), 1.5 * PI(), 0.0, 0.5 * PI()][i];
            let b = start + t / R;
            p = [leg[4] + cos(b) * R, leg[5] + sin(b) * R];
            break;
        }
        t -= bend;
    }
    [p[0] * side, p[1] * side]
}

fn update(dt) {
    if dt <= 0.0 || queue.is_empty() { return; }
    owed = (owed + queue.len() * LOOKS * dt).min(queue.len().to_float());
    while owed >= 1.0 {
        owed -= 1.0;
        drive!(turn);
        turn = (turn + 1) % queue.len();
    }
}

fn drive(i) {
    let one = queue[i];
    let at = get_translation(one.car);
    if at.is_empty() || vehicle_driver(one.car) != 0 { return; }
    // How far it has got: the point of the round nearest to it.
    let best = 1.0e9;
    let s = one.s;
    for k in 0..5 {
        let p = place!(one.s + k * 0.6, one.side);
        let d = hypot(p[0] - at[0], p[1] - at[2]);
        if d < best { best = d; s = one.s + k * 0.6; }
    }
    queue[i].s = s;
    one.s = s;
    one.at = at;
    let gap = 1.0e9;
    for k in 0..queue.len() {
        if k == i || queue[k].side != one.side { continue; }
        let d = (queue[k].s - s) % round;
        if d < 0.0 { d += round; }
        if d < gap { gap = d; }
    }
    let speed = abs(vehicle_speed(one.car));
    let ahead = place!(s + 5.0 + speed * 0.45, one.side);
    let later = place!(s + 7.0 + speed * 1.1, one.side);
    // The sharper the road turns ahead, the slower.
    let a = [ahead[0] - at[0], ahead[1] - at[2]];
    let b = [later[0] - ahead[0], later[1] - ahead[1]];
    let bend = 1.0 - (a[0] * b[0] + a[1] * b[1]) / (hypot(a[0], a[1]) * hypot(b[0], b[1])).max(0.01);
    let want = (cruise * (1.0 - 1.6 * bend)).max(4.5).min((gap - 8.0) * 0.8);
    if want < 0.3 || blocked!(one, ahead) {
        vehicle_drive(one.car, 0.0, 0.0);
        vehicle_brake(one.car, 1.0);
    } else {
        vehicle_brake(one.car, 0.0);
        vehicle_drive_to(one.car, ahead[0], 0.6, ahead[1], want);
    }
    // On its roof, or pushed off the road: back into the queue.
    let stuck = if speed < 0.4 && want > 2.0 { one.stuck + 1.0 / LOOKS } else { 0.0 };
    if stuck > 6.0 || at_odds!(one) {
        let q = place!(s + 1.0, one.side);
        let p = place!(s, one.side);
        vehicle_place(one.car, p[0], 0.75, p[1], atan(p[0] - q[0], p[1] - q[1]).to_degrees());
        stuck = 0.0;
    }
    queue[i].stuck = stuck;
}

fn at_odds(one) {
    let p = place!(one.s, one.side);
    one.at[1] < -2.0 || hypot(p[0] - one.at[0], p[1] - one.at[2]) > 14.0
}

// You, on foot in front of it.
fn blocked(one, ahead) {
    let me = find_by_name("Player");
    if vehicle_of(me) != 0 { return false; }
    let p = get_translation(me);
    if p.is_empty() { return false; }
    let way = [ahead[0] - one.at[0], ahead[1] - one.at[2]];
    let long = hypot(way[0], way[1]).max(0.01);
    let to = [p[0] - one.at[0], p[2] - one.at[2]];
    let along = (to[0] * way[0] + to[1] * way[1]) / long;
    let off = abs(to[0] * way[1] - to[1] * way[0]) / long;
    along > 0.0 && along < 13.0 && off < 1.5
}
