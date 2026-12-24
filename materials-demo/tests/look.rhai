// Pictures of every stand, with and without the new materials.
const TIMEOUT = 900;
const WINDOW = [960, 540];

fn picture(i, kind) {
    wait(0.4);
    tap("space");
    tap("p");
    if kind == "plain" { tap("m"); }
    tap(`${i}`);
    wait(0.3);
    screenshot(`${kind}-${i}`, #{ settle: 24 });
}

fn test_new_paint() { picture(1, "new"); }
fn test_new_skin() { picture(2, "new"); }
fn test_new_glass() { picture(3, "new"); }
fn test_plain_paint() { picture(1, "plain"); }
fn test_plain_skin() { picture(2, "plain"); }
fn test_plain_glass() { picture(3, "plain"); }
