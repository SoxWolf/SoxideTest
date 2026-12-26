// A trigger: the hero takes the coin by touching it.

fn on_collision(other) {
    if other == find_by_name("hero") { despawn(me()); }
}
