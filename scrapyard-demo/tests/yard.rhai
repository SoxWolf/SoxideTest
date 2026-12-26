// The crane, the belts, the separator, dents, tears and soft toys.
const TIMEOUT = 600;
const WINDOW = [960, 540];
const SCRIPT = "scrapyard";

fn setup() { wait(1.0); }

fn at(name) { get_translation(entity(name)) }

// Iron that hangs under the magnet, high over the ground.
fn hanging() {
    let m = at!("magnet");
    global_get(SCRIPT, "iron").filter(|e| {
        let p = get_translation(e);
        p[1] > 2.6 && p[1] < m[1] && hypot(p[0] - m[0], p[2] - m[2]) < 1.3
    })
}

fn test_the_crane_feeds_the_chute() {
    let held = [];
    for i in 0..80 {
        wait(0.25);
        let up = hanging!();
        if at!("magnet")[1] > 4.8 && up.len() > 0 { held = up; break; }
    }
    note(`${held.len()} pieces on the magnet`);
    check(held.len() > 0, "nothing hangs on the magnet");
    wait_until(|| !global_get(SCRIPT, "holding"), 15);
    wait(1.5);
    let p = get_translation(held[0]);
    note(`let go at ${p}`);
    check(p[1] < 4.0, "it still hangs");
}

fn test_belts_carry_to_the_heap() {
    let start = [];
    for e in global_get(SCRIPT, "iron") {
        let p = get_translation(e);
        if abs(p[0] + 8.0) < 0.6 && p[1] > 2.1 { start.push(e); }
    }
    check(start.len() > 4, "the first belt is empty");
    // The crane would take from the heap what arrives.
    tap("space");
    // What fell from the end may roll back under the belt: that counts too.
    let on_way = start;
    for i in 0..32 {
        wait(0.5);
        on_way = on_way.filter(|e| get_translation(e)[0] < -1.5);
    }
    note(`${start.len() - on_way.len()} of ${start.len()} reached the heap`);
    check(on_way.len() <= 2, "the belts lose what they carry");
}

fn test_things_float_until_the_separator_stops() {
    let inside = global_get(SCRIPT, "iron").filter(|e| get_translation(e)[0] > 8.0);
    let high = |inside| {
        let sum = 0.0;
        for e in inside { sum += get_translation(e)[1]; }
        sum / inside.len()
    };
    wait(5.0);
    let up = high.call(inside);
    tap("v");
    wait(4.0);
    let whirling = high.call(inside);
    tap("v");
    wait(4.0);
    let down = high.call(inside);
    note(`floating at ${up}, whirling at ${whirling}, then at ${down}`);
    check(up > 2.0 && whirling > 1.6, "they fell");
    check(down < 1.6, "they still float");
}

fn test_a_blast_dents_a_car_and_a_blade_cuts_a_tarp() {
    let car = entity("car 1");
    let before = dents(car);
    let p = at!("car 1");
    explosion(p[0] + 1.5, p[1], p[2] + 0.4, 3.0, 400.0, 3.0);
    wait(1.0);
    check(dents(car) > before, "no dent");
    let tarp = entity("tarp 1");
    check(!cloth_is_torn(tarp), "it is torn already");
    tap("5");
    wait(0.1);
    tap("c");
    wait(0.3);
    check(cloth_is_torn(tarp), "the cut does nothing");
}

fn test_a_lorry_load() {
    tap("j");
    wait(6.0);
    check(global_get(SCRIPT, "made") > 250, "no scrap came");
    check(at!("duck 1")[1] > 0.1, "a duck fell through the ground");
}
