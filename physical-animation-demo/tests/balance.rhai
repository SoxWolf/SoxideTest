// A push is answered with a step, a hard one ends on the ground and then on
// the feet again. Small pictures, because nobody looks at them.
const TIMEOUT = 300;
const WINDOW = [160, 90];

fn tap(keys) {
    for key in keys { press(key); }
    wait(0.1);
    for key in keys { release(key); }
}

fn stands_after_a_push(key, name) {
    tap([key]);
    wait(1.0);
    tap(["space"]);
    wait(6.0);
    let now = body_state(find_by_name(name));
    check(now == "animated" || now == "balancing", `the ${name} is ${now}`);
}

fn test_person_takes_a_push() { stands_after_a_push("1", "person"); }
fn test_dog_takes_a_push() { stands_after_a_push("2", "dog"); }
fn test_spider_takes_a_push() { stands_after_a_push("3", "spider"); }

fn test_person_falls_and_rises() {
    wait(1.0);
    tap(["shift", "space"]);
    wait(1.2);
    let person = find_by_name("person");
    let fell = body_state(person);
    check(fell == "falling" || fell == "down", `after a hard push it is ${fell}`);
    wait(9.0);
    check(body_state(person) != "limp", "it stayed limp");
}
