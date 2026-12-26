// Rooms behind the windows of a house, without a single triangle: where the
// eye's ray meets the walls of a box behind the pane.

fn dice(p: vec2<f32>) -> f32 {
    var q = fract(vec3<f32>(p.xyx) * 0.1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

fn lamp_color(k: f32) -> vec3<f32> {
    if k < 0.45 { return vec3<f32>(1.0, 0.55, 0.20); }
    if k < 0.75 { return vec3<f32>(1.0, 0.68, 0.34); }
    if k < 0.94 { return vec3<f32>(0.92, 0.88, 0.78); }
    return vec3<f32>(0.22, 0.72, 0.70);
}

// One room. `at` counts rooms, `size` is width, height and depth in meters.
fn room(at: vec2<f32>, normal: vec3<f32>, view: vec3<f32>, size: vec3<f32>, lit: f32, shelves: f32, time: f32) -> vec3<f32> {
    let cell = floor(at);
    let spot = vec3<f32>(fract(at) * size.xy, 0.0);
    let right = normalize(cross(vec3<f32>(0.0, 1.0, 0.0), normal));
    var way = vec3<f32>(-dot(view, right), -view.y, max(dot(view, normal), 0.02));
    way = select(way, vec3<f32>(0.0001), abs(way) < vec3<f32>(0.0001));
    let far = (select(vec3<f32>(0.0), size, way > vec3<f32>(0.0)) - spot) / way;
    let t = min(far.x, min(far.y, far.z));
    let hit = spot + way * t;

    let k = dice(cell + 0.5);
    let on = dice(cell + 7.3);
    let tint = lamp_color(dice(cell + 3.1));
    // Things on the walls, a little different in each room.
    let wall = mix(vec3<f32>(0.62, 0.56, 0.50), vec3<f32>(0.40, 0.36, 0.30), k);
    var color = wall;
    if t == far.y {
        color = select(vec3<f32>(0.16, 0.12, 0.10), vec3<f32>(0.80), way.y > 0.0);
    } else if t == far.z {
        let p = hit.xy / size.xy;
        let box = floor(p * vec2<f32>(5.0 + 4.0 * k, 4.0 + 7.0 * shelves));
        let b = dice(box + cell * 3.7);
        // Black, brass, ivory, and now and then something red or green.
        let which = dice(box.yx + cell);
        let kind = select(select(vec3<f32>(0.62, 0.40, 0.17), vec3<f32>(0.10, 0.08, 0.06), which < 0.42), select(vec3<f32>(0.42, 0.06, 0.03), vec3<f32>(0.12, 0.28, 0.24), which > 0.95), which > 0.90);
        let goods = select(kind, vec3<f32>(0.80, 0.72, 0.58), which > 0.62 && which < 0.90) * (0.45 + 0.75 * b);
        let amount = max(shelves, step(0.62, b) * step(p.y, 0.62));
        let board = step(0.12, fract(p.y * (4.0 + 7.0 * shelves)));
        color = mix(color, goods * board, amount * 0.85);
        // A screen that flickers in some.
        let tv = step(0.80, on) * step(abs(p.x - 0.5), 0.16) * step(abs(p.y - 0.42), 0.11);
        color += tv * vec3<f32>(0.8, 0.95, 0.9) * (1.6 + 0.9 * dice(vec2<f32>(floor(time * 7.0), k)));
    } else {
        let p = vec2<f32>(hit.z / size.z, hit.y / size.y);
        let b = dice(floor(p * vec2<f32>(4.0, 3.0)) + cell * 1.9);
        color = mix(color, color * (0.35 + b), step(p.y, 0.7));
        // The walls of a shop are panelled in dark wood.
        color = mix(color, vec3<f32>(0.34, 0.19, 0.08) * (0.35 + 0.8 * b), shelves * step(p.y, 0.86));
    }
    // One lamp under the ceiling.
    let lamp = vec3<f32>(size.x * (0.3 + 0.4 * k), size.y - 0.25, size.z * 0.5);
    let away = hit - lamp;
    var light = 1.7 / (0.7 + dot(away, away) * mix(0.55, 0.16, shelves));
    if t == far.y && way.y > 0.0 { light += 5.0 * smoothstep(0.35, 0.10, length(away.xz)); }
    var glow = color * tint * light;

    // Curtains, or blinds, right behind the pane.
    let q = fract(at);
    // A shop hides nothing.
    let drawn = select(dice(cell + 11.7), 0.3, shelves > 0.5);
    let folds = 0.60 + 0.25 * sin(q.x * 46.0 + 8.0 * k) + 0.12 * sin(q.x * 117.0);
    let cloth = tint * folds * 0.55 * (0.5 + 0.5 * q.y);
    if drawn > 0.52 && abs(q.x - 0.5) > (drawn - 0.52) * 0.9 { glow = cloth; }
    if drawn < 0.16 { glow = mix(glow, tint * 0.42, step(0.38, fract(q.y * 26.0)) * 0.9); }
    // The dark ones are not quite black: somebody left a light on in the hall.
    return glow * select(0.018, 0.55 + 0.75 * k, on < lit);
}

// The same room from so far away that it is one spot of light.
fn far_room(at: vec2<f32>, lit: f32) -> vec3<f32> {
    let cell = floor(at);
    let k = dice(cell + 0.5);
    let p = abs(fract(at) - 0.5);
    let pane = smoothstep(0.44, 0.34, p.x) * smoothstep(0.36, 0.26, p.y);
    // Whole floors work late, others have gone home.
    let floor_lit = lit * (0.35 + 1.3 * dice(vec2<f32>(cell.y, floor(cell.x / 9.0))));
    let light = select(0.012, 0.10 + 0.50 * k * k, dice(cell + 7.3) < floor_lit);
    return lamp_color(dice(cell + 3.1)) * light * pane;
}
