// What the two people must get done, with the network or without its file.
const TIMEOUT = 3600;
const WINDOW = [480, 270];
const PLACES = #{ sit: [-1.6, -4.62], pick: [2.11, -0.49], reach: [-4.32, -1.44], warm: [2.56, -3.4] };

fn setup() { wait(0.5); }

fn at(name, place) {
    let p = get_translation(find_by_name(name));
    hypot(p[0] - place[0], p[2] - place[1]) < 0.05 && motion_state(find_by_name(name)) == "there"
}

fn test_each_goes_about_its_errands() {
    wait_until(|| at("man", PLACES.reach) && at("woman", PLACES.pick), 12.0);
    wait_until(|| at("man", PLACES.sit), 15.0);
    wait_until(|| at("woman", PLACES.warm), 15.0);
}

fn test_the_player_sends_and_walks_the_man() {
    tap("4");
    wait_until(|| at("man", PLACES.warm), 12.0);
    hold("a", 2.5);
    let p = get_translation(find_by_name("man"));
    check(p[0] < 1.4, `he should walk to the left, he is at ${p}`);
    wait_until(|| motion_state(find_by_name("man")) == "", 5.0);
}

fn test_without_the_network_it_goes_on() {
    tap("n");
    tap("1");
    wait_until(|| at("man", PLACES.sit), 12.0);
}
