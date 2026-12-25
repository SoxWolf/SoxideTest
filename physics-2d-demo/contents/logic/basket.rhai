// Counts what falls in: whatever has a body, so not the hero.

export let balls = 0;

fn on_collision(other) {
    if velocity_2d(other).len() == 2 { balls += 1; }
}
