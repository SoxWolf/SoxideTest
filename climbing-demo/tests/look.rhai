// The geckos hold on, keep off the ceilings when told to, ride the beam, and
// let go; and pictures of the ruin.
const TIMEOUT = 600;
const WINDOW = [960, 540];

fn gecko(i) { entity(`gecko ${i}`) }

fn setup() {
    wait_until(|| nav3d_ready(), 20);
    wait(2.0);
}

fn test_they_hold_on_and_reach_the_vault() {
    let on_vault = 0;
    let lost = 0;
    let on_tower = 0;
    let least = 100.0;
    let was = [];
    let gone = [];
    for i in 1..41 { was.push(get_translation(gecko(i))); gone.push(0.0); }
    for t in 0..1800 {
        wait_frames(1);
        for i in 1..41 {
            let out = climb_surface(gecko(i));
            let p = get_translation(gecko(i));
            if out.is_empty() { lost += 1; continue; }
            if out[1] < -0.8 && p[1] > 4.0 { on_vault += 1; }
            if p[0] > 9.0 && p[1] > 1.0 { on_tower += 1; }
            let w = was[i - 1];
            gone[i - 1] += abs(p[0] - w[0]) + abs(p[1] - w[1]) + abs(p[2] - w[2]);
            was[i - 1] = p;
        }
    }
    let still = 0;
    for i in 10..41 { if gone[i - 1] < 4.0 { still += 1; } }
    note(`${on_vault} ticks on the vault, ${on_tower} on the tower, ${lost} in the air, ${still} hardly moved`);
    check(on_vault > 2000, "nobody goes over the vault");
    check(on_tower > 300, "nobody goes to the tower");
    check(lost < 100, "they fall");
    check(still < 3, "some do not move");
}

fn test_without_ceilings_they_come_down() {
    tap("2");
    wait(12.0);
    // Under a ledge or the edge of an arch, but not along a ceiling.
    let since = [];
    let longest = 0;
    for i in 1..41 { since.push(0); }
    for t in 0..600 {
        wait_frames(1);
        for i in 1..41 {
            let out = climb_surface(gecko(i));
            let hangs = !out.is_empty() && out[1] < -0.8;
            since[i - 1] = if hangs { since[i - 1] + 1 } else { 0 };
            longest = max(longest, since[i - 1]);
        }
    }
    note(`never longer than ${longest} ticks under a ceiling`);
    check(longest < 45, "they still go over ceilings");
}

fn test_they_let_go_and_go_on() {
    press("space");
    wait(2.5);
    for i in 1..41 {
        let out = climb_surface(gecko(i));
        check(out.is_empty() || out[1] > 0.5, `gecko ${i} still hangs on: ${out}`);
    }
    release("space");
    wait(15.0);
    let up = 0;
    for i in 1..41 { if get_translation(gecko(i))[1] > 2.0 { up += 1; } }
    note(`${up} are up again`);
    check(up > 12, "they stay on the ground");
}

fn test_the_beam_carries_them() {
    // Nobody falls while it swings, with some of them on it.
    for turn in 0..2 {
        tap("b");
        for t in 0..240 {
            wait_frames(1);
            for i in 1..41 {
                let p = get_translation(gecko(i));
                check(p[1] > -0.2, `gecko ${i} fell out of the world`);
            }
        }
    }
}

// One picture each: after the first one every frame is drawn.
fn test_picture_of_the_cloister() {
    wait(9.0);
    screenshot("cloister");
}

fn test_picture_under_the_vault() {
    tap("c");
    wait(9.0);
    screenshot("under the vault");
}

fn test_picture_of_a_gecko() {
    tap("c"); tap("c");
    wait(6.0);
    screenshot("a gecko");
}

fn test_picture_of_a_hunter() {
    tap("c"); tap("c"); tap("c");
    wait(8.0);
    screenshot("a hunter");
}

fn test_picture_of_the_beam() {
    tap("c"); tap("c"); tap("c"); tap("c");
    wait(8.0);
    screenshot("the beam");
}
