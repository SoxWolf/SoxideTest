// The birds find other ways when arches are shut, and pictures of the lake.
const TIMEOUT = 600;
const WINDOW = [960, 540];

fn at(name) { get_translation(entity(name)) }

fn setup() { wait_until(|| nav3d_ready(), 20); }

fn test_gulls_cross_the_aqueduct() {
    let from = at("gull 1");
    wait(1.0);
    wait_until(|| at("gull 1")[2] * from[2] < 0.0, 30);
    // Nobody is in the masonry: 1.5 m to each side of the middle.
    for t in 0..600 {
        wait_frames(1);
        for i in 1..37 {
            let p = at(`gull ${i}`);
            if abs(p[2]) < 1.4 && p[1] < 11.0 {
                let from_middle = abs(((p[0] + 21.0) % 8.4) - 4.2);
                check(from_middle < 2.9, `gull ${i} is in a pier: ${p}`);
            }
        }
    }
}

fn test_shut_arches_send_them_over_the_top() {
    tap("g");
    wait(6.0);
    let highest = 0.0;
    let through = 0;
    let was = [];
    for i in 1..37 { was.push(at(`gull ${i}`)); }
    for t in 0..900 {
        wait_frames(1);
        for i in 1..37 {
            let p = at(`gull ${i}`);
            highest = max(highest, p[1]);
            if p[2] * was[i - 1][2] < 0.0 {
                through += 1;
                check(p[1] > 10.8, `gull ${i} went through a shut arch: ${p}`);
            }
            was[i - 1] = p;
        }
    }
    note(`${through} crossed, the highest at ${highest} m`);
    check(through > 5, "nobody crossed");
}

fn test_carps_stay_in_the_water() {
    for t in 0..900 {
        wait_frames(1);
        for i in 1..41 {
            let p = at(`carp ${i}`);
            check(p[1] < 0.0 && p[1] > -6.5, `carp ${i} at ${p}`);
        }
    }
}

// The map is made while the birds already fly, so they are not at the same
// place in every run: few pixels in the wide views, all of them behind the
// eagle.
const BIRDS_DIFFER = 0.02;

// One picture each: after the first one every frame is drawn.
fn test_picture_of_the_lake() {
    wait(5.0);
    screenshot("lake", #{ max_different: BIRDS_DIFFER });
}

fn test_picture_of_shut_arches() {
    wait(2.0);
    tap("2"); tap("3");
    wait(4.0);
    screenshot("two arches shut", #{ max_different: BIRDS_DIFFER });
}

fn test_picture_of_a_gull() {
    tap("c");
    wait(4.0);
    screenshot("a gull", #{ max_different: BIRDS_DIFFER });
}

fn test_picture_of_the_eagle() {
    tap("c"); tap("c");
    wait(6.0);
    screenshot("the eagle", #{ max_different: 1.0 });
}

fn test_picture_of_a_carp() {
    tap("c"); tap("c"); tap("c");
    wait(6.0);
    screenshot("a carp", #{ max_different: BIRDS_DIFFER });
}
