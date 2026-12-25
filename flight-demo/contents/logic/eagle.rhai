// The eagle goes after one gull, then after another.

// Seconds it stays behind the same one.
export let patience = 9.0;

let hunt = #{ next: 0 };

fn start() {
    choose!();
    every(patience, "choose");
}

fn choose() {
    let gulls = entities_with_tag("Gull");
    if gulls.is_empty() { return; }
    hunt.next = (hunt.next + 7) % gulls.len();
    nav3d_target(me(), gulls[hunt.next]);
}
