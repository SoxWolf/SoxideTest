// What the district costs: run alone, after the others.
const TIMEOUT = 1800;

// The key M goes through every technology and puts all of them back.
fn test_measuring_comes_to_an_end() {
    wait(1.0);
    let was = [get_graphics("gi"), get_graphics("fog"), get_graphics("vsync")];
    tap("m");
    wait(53.0);
    check_eq([get_graphics("gi"), get_graphics("fog"), get_graphics("vsync")], was);
}

fn perf_avenue() {
    wait(6.0);
    tap("1");
    measure("avenue", 3.0, #{ draw_calls: 2500, texture_mb: 600.0 });
}
