// The host's side of a match, without anybody joining.
// From the engine's folder:
//   cargo run -p soxide-editor -- test ../SoxideTest/multiplayer-demo
const TIMEOUT = 120;

fn host() {
    wait_frames(2);
    ui_set_text("name", "Ann");
    click_ui("host");
    wait_until(|| data_get("board", []).len() == 1, 2);
    check_eq(net_state(), "hosting");
    data_get("my pawn")
}

fn test_the_host_plays_too() {
    let me = host();
    check_eq(data_get("board")[0].name, "Ann");
    let before = get_translation(me)[0];
    hold("d", 0.5);
    check(get_translation(me)[0] > before + 1.0);
}

fn test_a_coin_goes_into_the_bag() {
    let me = host();
    wait(0.5);
    set_translation(me, 0.0, 1.0, 0.0);
    wait_until(|| data_get("bag", 0) == 1, 2);
}

fn test_a_ball_flies_and_is_gone() {
    host();
    tap("f");
    wait_until(|| find_by_name("ball") != 0, 1);
    wait_until(|| find_by_name("ball") == 0, 4);
}

fn test_the_host_talks() {
    host();
    tap("enter");
    wait_frames(3);
    type_text("hello");
    tap("enter");
    wait_until(|| "Ann: hello" in data_get("news"), 1);
}

fn test_leaving_clears_the_arena() {
    let me = host();
    click_ui("leave");
    wait_until(|| net_state() == "offline", 1);
    wait_frames(2);
    check(!is_alive(me));
    check(find_by_name("coin") == 0);
    check(find_by_name("body") == 0);
}

fn test_nobody_answers() {
    allow_errors();
    wait_frames(2);
    click_ui("join");
    wait_until(|| net_error() != "", 15);
    check_eq(net_error(), "nobody answers at 127.0.0.1:7777");
}
