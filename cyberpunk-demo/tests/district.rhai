// Everything lives at the same time: people walk, cars keep to the road,
// drones and carps fly, the dog patrols, things break.
const TIMEOUT = 300;

fn setup() { wait(4.0); }

fn moved(all, seconds, least) {
    let was = [];
    for e in all { was.push(get_translation(e)); }
    wait(seconds);
    let many = 0;
    for i in 0..all.len() {
        let p = get_translation(all[i]);
        if hypot(p[0] - was[i][0], p[2] - was[i][2]) > least * seconds { many += 1; }
    }
    many
}

fn test_people_walk_and_stay_off_the_road() {
    let all = entities_with_tag("Citizen");
    check_eq(all.len(), 420);
    let many = moved!(all, 3.0, 0.4);
    note(`${many} of 420 are on their way`);
    check(many > 330, "the crowd is stuck");
    for e in all {
        let p = get_translation(e);
        check(p[1] > 0.3 && abs(p[0]) > 6.0, `somebody is on the avenue, at ${p}`);
    }
}

fn test_cars_go_round_the_blocks() {
    let cars = entities_with_tag("Vehicle");
    for k in 0..4 {
        check(moved!(cars, 4.0, 1.0) >= cars.len() - 2, "a jam");
        for c in cars {
            let p = get_translation(c);
            check(p[1] > 0.3 && p[1] < 1.0, `a car has left the road at ${p}`);
            check(abs(p[0]) < 81.0 && abs(p[2]) < 71.0, `a car is lost at ${p}`);
        }
    }
}

fn test_what_flies_finds_its_way() {
    let drones = entities_with_tag("Drone");
    check_eq(drones.len(), 18);
    check(moved!(drones, 3.0, 0.5) > 13, "the drones hang about");
}

fn test_the_dog_patrols() {
    let dog = find_by_name("robot dog");
    let a = body_center(dog);
    wait(6.0);
    let b = body_center(dog);
    check(hypot(a[0] - b[0], a[2] - b[2]) > 2.0, "it stays where it is");
    check_eq(body_state(dog), "balancing");
}

fn test_you_walk_and_drive() {
    tap("0");
    wait(0.2);
    let me = find_by_name("Player");
    let was = get_translation(me);
    press("w");
    wait(1.0);
    release("w");
    let p = get_translation(me);
    check(hypot(p[0] - was[0], p[2] - was[2]) > 2.0, "she does not walk");
    // To the nearest car that stands still for her.
    check(vehicle_enter(me, entities_with_tag("Vehicle")[0]), "she cannot get in");
    press("w");
    wait(2.0);
    release("w");
    check(vehicle_speed(me) > 3.0, "the car does not go");
}

fn test_a_blast_breaks_things() {
    tap("3");
    // What breaks is cut to pieces on other threads first.
    wait(2.0);
    let eye = find_by_name("camera");
    set_translation(eye, 5.0, 1.6, 4.2);
    look_at(eye, 11.9, 1.1, 4.2);
    tap("g");
    wait(0.3);
    check(is_broken(find_by_name("vending machine 3")), "the vending machine in the middle of the blast stands");
    check(!is_broken(find_by_name("vending machine 1")), "one 18 m away breaks as well");
}
