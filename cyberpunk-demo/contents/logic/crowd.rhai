// The people of the district: they come out when the game starts, and each
// walks from one place of the block to the next, around everybody else.

// How many walk. 0 empties the streets.
export let people = 420;
export let standing = 46;

const WHO = ["clerk", "courier", "punk", "lady", "drifter", "hacker", "trader", "singer"];
// Where they go: x from, x to, z from, z to, and how many of a hundred. The
// first three belong to the west block, the others to the east one.
const PLACES = [
    [-11.4, -8.3, -56.0, 56.0, 28], [-21.0, -13.5, -23.0, 8.0, 14], [-44.0, -36.0, -23.0, 8.0, 8],
    [9.2, 11.4, -56.0, 56.0, 34], [9.0, 70.0, 58.6, 62.0, 8], [68.6, 72.0, -56.0, 56.0, 8],
];
const WEST = 3;
// Seconds until everybody has been asked once if they have arrived.
const ROUND = 3.0;

let crowd = [];
let west = [];
let goals = [];
let next = 0.0;
let throws = 0;

fn chance() {
    throws += 1;
    let x = sin(to_float(throws) * 12.9898) * 43758.5453;
    x - x.floor()
}

fn somewhere(from, to) {
    let all = 0;
    for i in from..to { all += PLACES[i][4]; }
    let at = chance!() * all;
    for i in from..to {
        at -= PLACES[i][4];
        if at < 0.0 {
            let p = PLACES[i];
            return [p[0] + (p[1] - p[0]) * chance!(), p[2] + (p[3] - p[2]) * chance!()];
        }
    }
    let p = PLACES[from];
    [p[0], p[2]]
}

fn start() {
    let share = 0;
    for i in 0..WEST { share += PLACES[i][4]; }
    for i in 0..people {
        let in_west = i % 100 < share;
        let at = if in_west { somewhere!(0, WEST) } else { somewhere!(WEST, PLACES.len()) };
        let one = spawn_entity(`entities/${WHO[i % WHO.len()]}.soxentity`, at[0], 1.08, at[1]);
        crowd.push(one);
        west.push(in_west);
        goals.push(at);
    }
    stand_about!();
    nav_rebuild();
    for i in 0..people { walk_on!(i); }
}

// Twos and threes who talk, and those who eat at the stall.
fn stand_about() {
    for i in 0..standing {
        let group = i / 3;
        let a = group * 2.4;
        let middle = if group < 3 { [9.0, -1.9 + group * 1.3] }
            else if group % 2 == 0 { [-28.0 + cos(a) * 9.4, -7.5 + sin(a) * 9.2] }
            else { [(if group % 4 == 1 { 11.5 } else { -11.5 }), -52.0 + (group * 37 % 100)] };
        let turn = i * 2.094 + group;
        let x = middle[0] + cos(turn) * 0.62;
        let z = middle[1] + sin(turn) * 0.62;
        let one = spawn_entity(`entities/${WHO[(i * 3 + group) % WHO.len()]} at rest.soxentity`, x, 0.15, z);
        // They look at each other, along +Z.
        set_euler(one, 0.0, atan(middle[0] - x, middle[1] - z).to_degrees(), 0.0);
    }
}

fn walk_on(i) {
    let to = if west[i] { somewhere!(0, WEST) } else { somewhere!(WEST, PLACES.len()) };
    goals[i] = to;
    nav_goal_pos(crowd[i], to[0], 0.15, to[1]);
}

fn update(dt) {
    let many = crowd.len();
    if many == 0 { return; }
    let from = next.to_int();
    next += dt * many / ROUND;
    for k in from..next.to_int().min(from + many) {
        let i = k % many;
        let p = get_translation(crowd[i]);
        if p.is_empty() { continue; }
        if hypot(p[0] - goals[i][0], p[2] - goals[i][1]) < 1.6 { walk_on!(i); }
    }
    if next > many { next -= many; }
}
