// Pictures of the lake.
const TIMEOUT = 300;
const WINDOW = [960, 540];

fn test_afternoon() {
    wait(3.0);
    screenshot("afternoon");
}

fn test_evening() {
    set_time_of_day(18.2);
    wait(3.0);
    screenshot("evening");
}

fn test_raft_moves() {
    wait(1.0);
    let raft = find_by_name("raft");
    let from = get_translation(raft);
    press("d");
    wait(2.0);
    release("d");
    let to = get_translation(raft);
    check(to[0] > from[0] + 0.5, `the raft went from ${from} to ${to}`);
}
