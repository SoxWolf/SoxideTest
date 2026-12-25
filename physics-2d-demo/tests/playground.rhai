// Run them with: soxide-editor test physics-2d-demo

const TIMEOUT = 60;
const WINDOW = [960, 540];

let hero = 0;

fn setup() {
    hero = entity("hero");
    wait_until(|| body_on_floor(hero), 3);
}

fn x_of(e) { get_position_2d(e)[0] }
fn y_of(e) { get_position_2d(e)[1] }

fn test_walks_over_the_hill_on_its_feet() {
    press("d");
    let top = 0.0;
    while x_of(hero) < 19.0 {
        wait_frames(1);
        check(body_on_floor(hero), "left the ground at " + x_of(hero));
        top = max(top, y_of(hero));
    }
    release("d");
    check_near(top, 6.5, 0.02);
    check_near(y_of(hero), 3.5, 0.02);
}

fn test_a_crate_on_the_button_opens_the_door() {
    let door = entity("door");
    set_position_2d(hero, 19.0, 3.5);
    press("d");
    wait_until(|| y_of(door) > 4.6, 8);
    release("d");
    wait(2.0);
    check_near(y_of(door), 7.4, 0.01);
    check(!touching_2d(entity("button")).contains(hero), "a crate holds it, not the hero");
}

fn test_the_ferry_and_the_lift_carry_the_hero() {
    let ferry = entity("ferry");
    wait_until(|| x_of(ferry) < 39.6 && velocity_2d(ferry)[0] == 0.0, 12);
    set_position_2d(hero, 39.5, 3.6);
    wait_until(|| x_of(hero) > 48.4, 8);
    check_near(x_of(hero), x_of(ferry), 0.05);
    let lift = entity("lift");
    set_position_2d(hero, 52.5, y_of(lift) + 0.9);
    wait_until(|| y_of(hero) > 8.4, 12);
    check(body_floor(hero) == lift, "stands on the lift");
}

fn test_balls_count_in_the_basket() {
    let goal = entity("goal");
    set_position_2d(hero, 55.0, 8.5);
    tap("d");
    for i in 0..3 {
        let ball = spawn_entity("entities/ball.soxentity");
        set_position_2d(ball, 59.5 + (i - 1) * 0.4, 11.0 + i);
    }
    wait_until(|| script_get(goal, "balls") == 3, 4);
}

fn test_digging_lets_things_fall() {
    set_position_2d(hero, 19.5, 3.5);
    wait(0.2);
    tap("e");
    wait_until(|| y_of(hero) < 2.6, 2);
    tap("r");
    wait(0.5);
    check(tile_solid(19.5, 2.5), "starting again puts the tile back");
}

fn test_coins_are_taken_by_touching_them() {
    let before = entity_count();
    set_position_2d(hero, 34.0, 6.4);
    wait_until(|| entity_count() < before, 2);
}

fn test_the_plank_tips_under_the_hero() {
    let plank = entity("seesaw");
    set_position_2d(hero, 35.6, 5.2);
    wait_until(|| get_rotation_2d(plank) < -8.0, 3);
}

fn test_a_crate_floats_in_the_river() {
    let crate = spawn_entity("entities/crate.soxentity");
    set_position_2d(crate, 46.0, 5.0);
    wait_until(|| y_of(crate) < 2.0, 3);
    wait(3.0);
    check_near(y_of(crate), 2.2, 0.25);
    check(x_of(crate) > 46.5, "the water carries it along");
}
