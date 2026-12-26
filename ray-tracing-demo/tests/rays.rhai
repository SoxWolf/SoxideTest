// Fewer rays for the same picture, and pictures of where they go.
const TIMEOUT = 900;
const WINDOW = [480, 270];

fn setup() {
    wait(1.0);
    tap("space");
    tap("p");
}

fn visit(scene) {
    tap(scene);
    wait(1.0);
    settle();
}

// Nothing is drawn in a test until it asks for it, and light settles over
// frames.
fn settle() {
    measure("frames", 0.6);
}

// `[by need, as many for every pixel]`.
fn compared(scene, name) {
    visit(scene);
    let few = traced_rays();
    screenshot(name);
    tap("n");
    check(!get_graphics("adaptive_rays"), "N does nothing");
    settle();
    let many = traced_rays();
    note(`${few} rays by need, ${many} without`);
    [few, many]
}

fn test_the_hall_takes_a_fraction_of_the_rays() {
    let rays = compared("1", "the hall");
    check(rays[0] > 0 && rays[0] * 3 < rays[1], "too many rays by need");
}

// Its lamps are noisy nearly everywhere.
fn test_the_market_stays_within_the_budget() {
    let rays = compared("2", "the market");
    check(rays[0] > 0 && rays[0] <= rays[1] * 1.05, "more rays than the budget");
}

fn test_picture_of_the_rays_in_the_market() {
    tap("v");
    visit("2");
    screenshot("the rays in the market");
}

fn test_picture_of_the_rays_in_the_hall() {
    tap("v");
    visit("1");
    screenshot("the rays in the hall");
}

fn test_picture_of_the_rays_in_the_studio() {
    visit("3");
    screenshot("the studio");
    tap("v");
    settle();
    screenshot("the rays in the studio");
}
