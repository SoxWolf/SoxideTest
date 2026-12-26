// The robot dog walks its round of the plaza; what it has learned keeps it on
// its feet.
export let speed = 1.1;

const ROUND = [[-14.5, 5.5], [-18.5, 5.8], [-36.5, 5.0], [-38.5, -8.0], [-36.0, -20.5], [-19.0, -20.5], [-14.5, -8.0]];
let next = 0;

fn update(dt) {
    let at = body_center(me());
    if at.is_empty() { return; }
    let to = ROUND[next];
    let d = [to[0] - at[0], to[1] - at[2]];
    let far = hypot(d[0], d[1]);
    if far < 1.2 { next = (next + 1) % ROUND.len(); return; }
    body_go(me(), d[0] / far * speed, d[1] / far * speed);
    let lamp = find_by_name("robot dog lamp");
    set_translation(lamp, at[0], at[1] + 0.7, at[2]);
}
