// What the robot and the cow must be able to do.
const TIMEOUT = 600;

fn setup() { wait(1.0); }

fn test_the_robot_walks_the_course() {
    let r = find_by_name("robot");
    let from = body_center(r);
    let down = 0;
    let far = 0.0;
    for i in 0..60 {
        wait(1.0);
        if body_state(r) != "balancing" { down += 1; }
        let at = body_center(r);
        far = far.max(at[0] - from[0]);
        if i % 10 == 9 { note(`${i + 1} s: ${body_state(r)} at ${at}`); }
    }
    check(far > 15.0, `it only got ${far} m along the yard`);
    check(down < 5, `it lay on the ground for ${down} s`);
}

fn test_the_robot_takes_a_shove() {
    let r = find_by_name("robot");
    tap("space");
    wait(3.0);
    check_eq(body_state(r), "balancing");
}

fn test_the_cow_walks_the_meadow() {
    let c = find_by_name("cow");
    let from = body_center(c);
    wait(15.0);
    let at = body_center(c);
    check(hypot(at[0] - from[0], at[2] - from[2]) > 3.0, `from ${from} to ${at}`);
    check_eq(body_state(c), "balancing");
}

fn test_a_dozen_more_come_and_go() {
    tap("m");
    wait(4.0);
    let up = 0;
    let all = 0;
    for e in entities() {
        let state = body_state(e);
        if state == "none" { continue; }
        all += 1;
        if state == "balancing" { up += 1; }
    }
    check_eq(all, 14);
    check(up >= 12, `${up} of ${all} on their feet`);
    tap("m");
    wait(0.5);
}

fn test_it_walks_by_the_rules_alone() {
    let r = find_by_name("robot");
    tap("n");
    wait(1.0);
    let from = body_center(r);
    wait(5.0);
    let at = body_center(r);
    check(hypot(at[0] - from[0], at[2] - from[2]) > 1.5, `from ${from} to ${at}`);
}
