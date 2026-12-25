// What the keys do to hair and horse, and a picture of each of the three.
const TIMEOUT = 900;
const WINDOW = [960, 540];

fn setup() { wait(0.3); }

fn test_every_key_dresses_her() {
    let girl = entity("girl");
    let seen = [];
    for i in 0..4 {
        seen.push(hair(girl)[0]);
        tap("h");
    }
    check(seen[0] != seen[1] && seen[1] != seen[2] && seen[2] != seen[3], `${seen}`);
    check(hair(girl)[0] == seen[0], "four styles, then the first again");
    tap("b");
    check(hair(girl) == [] && hair(entity("cow")) == [], "all of them are bare");
    tap("b");
    check(hair(girl)[0] == seen[0] && hair(entity("cow")).len() == 3, "and dressed again");
}

fn test_the_horse_goes_around() {
    let horse = entity("horse");
    let from = get_translation(horse);
    tap("g");
    wait(4.0);
    check(anim_clip(horse) == "gallop", anim_clip(horse));
    let at = get_translation(horse);
    let far = sqrt((at[0] - from[0]) ** 2.0 + (at[2] - from[2]) ** 2.0);
    check(far > 6.0, `${far} m from where it stood`);
    let ring = sqrt((at[0] + 8.5) ** 2.0 + (at[2] - 6.0) ** 2.0);
    check(abs(ring - 7.0) < 0.05, `${ring} m from the middle`);
    tap("g");
    wait(3.0);
    check(anim_clip(horse) == "stand", anim_clip(horse));
}

// One picture each: after the first one every frame is drawn.
fn show(name, who, around, near) {
    tap(who);
    global_set("hair_demo", "around", around);
    global_set("hair_demo", "near", near);
    wait(0.8);
    screenshot(name);
}

fn test_picture_of_long_hair() { show!("long hair", "1", 0.0, 1.0); }

fn test_picture_of_ringlets() {
    tap("h");
    show!("ringlets", "1", 0.0, 1.0);
}

fn test_picture_of_a_tail() {
    tap("h");
    tap("h");
    show!("pony tail", "1", 45.0, 1.0);
}

fn test_picture_of_a_bob() {
    for i in 0..3 { tap("h"); }
    show!("bob", "1", 0.0, 1.0);
}

fn test_picture_of_a_storm() {
    tap("v");
    show!("storm", "1", 0.0, 1.3);
}

fn test_picture_of_the_horse() { show!("horse", "2", 0.0, 0.9); }

fn test_picture_of_a_gallop() {
    tap("g");
    wait(3.0);
    show!("gallop", "2", 0.0, 1.1);
}

fn test_picture_of_the_cow() { show!("cow", "3", -10.0, 0.75); }
