// Lanes of flying cars between the houses, and the train overhead.

export let flyers = 72;
export let drones = 18;
export let koi = 9;

// Along: 0 = Z, 1 = X. Where across, how high, metres a second, length.
const LANES = [
    [0, -3.6, 30.0, 19.0, 520.0], [0, 3.6, 34.0, -17.0, 520.0], [0, -5.0, 47.0, 26.0, 640.0], [0, 5.0, 52.0, -24.0, 640.0],
    [1, -76.0, 40.0, 16.0, 420.0], [1, -64.0, 44.0, -18.0, 420.0], [1, 70.0, 38.0, 15.0, 420.0], [1, -250.0, 78.0, 21.0, 640.0], [1, -262.0, 86.0, -23.0, 640.0],
];
const TRAIN = [17.2, 22.0, 520.0]; // length of a car, speed, how far until it comes again

let fleet = [];
let clock = 0.0;
let train = [];

fn start() {
    for i in 0..flyers {
        let lane = LANES[i % LANES.len()];
        let kind = if i == 4 { 2 } else { [1, 3, 4, 1][i % 4] };
        let one = spawn_entity(`entities/flyer ${kind}.soxentity`, 0.0, -50.0, 0.0);
        // Not evenly spaced: nobody flies in step.
        let at = lane[4] * ((i / LANES.len()) + 0.7 * sin(i * 2.1) * 0.5 + 0.5) / (flyers / LANES.len() + 1);
        fleet.push(#{ body: one, lane: lane, at: at, own: i * 1.7 });
        set_euler(one, 0.0, if lane[0] == 0 { if lane[3] > 0.0 { 180.0 } else { 0.0 } } else if lane[3] > 0.0 { -90.0 } else { 90.0 }, 0.0);
    }
    for i in 0..drones { spawn_entity("entities/drone.soxentity", -6.0 + i * 5 % 13, 9.0 + i * 3 % 12, -50.0 + i * 5.7); }
    for i in 0..koi { spawn_entity(`entities/koi ${i % 3 + 1}.soxentity`, -36.0 + i * 2.0, 6.0 + i % 4 * 1.5, -7.5 + (if i % 2 == 0 { 8.0 } else { -8.0 })); }
    for i in 1..5 { train.push(find_by_name(`train ${i}`)); }
}

fn update(dt) {
    clock += dt;
    for one in fleet {
        let lane = one.lane;
        let far = (one.at + abs(lane[3]) * clock) % lane[4] - lane[4] * 0.5;
        if lane[3] < 0.0 { far = -far; }
        // Those along the avenue come from behind the pyramid.
        if lane[0] == 0 { far -= 120.0; }
        let sway = sin(clock * 0.5 + one.own);
        let up = lane[2] + 0.9 * sway;
        let across = lane[1] + 0.7 * sin(clock * 0.31 + one.own * 2.0);
        if lane[0] == 0 { set_translation(one.body, across, up, far); } else { set_translation(one.body, far, up, across); }
    }
    let head = (clock * TRAIN[1] + 230.0) % TRAIN[2] - 230.0;
    for i in 0..train.len() { set_translation(train[i], head + (i - 1.5) * TRAIN[0], 11.0, -70.0); }
}
