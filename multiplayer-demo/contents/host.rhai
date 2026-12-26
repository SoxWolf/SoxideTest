// The rules. Only the host runs them: players ask, the host decides, so
// nobody can cheat by changing their own copy.
//
// Asked for by a player:   hello(name), throw(), say(text)
// Told by the host:        board(rows), news(line), bag(coins) to one
//                          player only, hit() to the player that was hit

let game = #{ on: false };

fn colors() { ["red", "blue", "green", "yellow"] }
fn starts() { [[-6.0, 5.0], [6.0, 5.0], [-6.0, -5.0], [6.0, -5.0]] }
fn coin_spots() { [[0.0, 0.0], [-4.0, 0.0], [4.0, 0.0], [0.0, -6.0], [0.0, 6.0], [-8.0, 0.0], [8.0, 0.0]] }
fn damage() { 25 }

fn update(dt) {
    if net_state() != "hosting" {
        if game.on { game.end(); }
        return;
    }
    if !game.on { game.begin(); }
    game.look_who_left();
    // The host is a player too, without a network in between.
    for wish in data_get("wishes", []) {
        if wish[0] == "throw" { game.throw_ball(0); }
        if wish[0] == "say" { game.say(0, wish[1]); }
    }
    data_set("wishes", []);
    game.fly(dt);
    game.collect(dt);
}

fn on_net_hello(name, from) { game.welcome(from, name); }
fn on_net_throw(value, from) { game.throw_ball(from); }
fn on_net_say(text, from) { game.say(from, text); }

fn begin() {
    this.on = true;
    this.players = #{};
    this.balls = [];
    this.coins = [];
    for spot in coin_spots() {
        this.coins.push(#{ spot: spot, e: 0, wait: 0.0 });
    }
    data_set("wishes", []);
    this.welcome(0, data_get("my name"));
}

fn end() {
    this.on = false;
    for id in this.players.keys() { remove_all(this.players[id].pawn); }
    for ball in this.balls { despawn(ball.e); }
    for coin in this.coins { if coin.e != 0 { despawn(coin.e); } }
}

// A player has parts; despawn() alone would leave them standing.
fn remove_all(e) {
    for part in children_of(e) { remove_all(part); }
    despawn(e);
}

// -- Players ---------------------------------------------------------------

fn welcome(id, name) {
    let key = "" + id;
    if key in this.players { return; }
    let taken = this.players.values().map(|p| p.color);
    let place = 0;
    while place < 3 && colors()[place] in taken { place += 1; }
    let color = colors()[place];
    let start = starts()[place];

    let pawn = spawn_entity("players/" + color + ".soxentity", start[0], 1.0, start[1]);
    net_replicate(pawn);
    if id == 0 {
        data_set("my pawn", pawn);
    } else {
        // From here on this client's keys move it.
        net_bind_controller(id, pawn);
    }
    this.players[key] = #{
        name: tidy(name, 16, "Player"), color: color, pawn: pawn, start: start,
        hp: 100, wins: 0, coins: 0, threw: -10.0,
    };
    this.tell_all(this.players[key].name + " is here");
    this.show_board();
    this.show_bag(key);
}

fn look_who_left() {
    let here = net_clients();
    for key in this.players.keys() {
        if key == "0" || parse_int(key) in here { continue; }
        let gone = this.players.remove(key);
        remove_all(gone.pawn);
        this.tell_all(gone.name + " left");
        this.show_board();
    }
}

fn say(id, text) {
    let key = "" + id;
    if !(key in this.players) { return; }
    let text = tidy(text, 80, "");
    if text != "" { this.tell_all(this.players[key].name + ": " + text); }
}

// A client can send anything, so what it sent is checked.
fn tidy(text, longest, otherwise) {
    if type_of(text) != "string" { return otherwise; }
    text.trim();
    text.truncate(longest);
    if text == "" { otherwise } else { text }
}

// -- Balls: damage ---------------------------------------------------------

fn throw_ball(id) {
    let key = "" + id;
    if !(key in this.players) { return; }
    let p = this.players[key];
    if time_elapsed() - p.threw < 0.35 { return; }
    this.players[key].threw = time_elapsed();
    let at = get_translation(p.pawn);
    let ahead = get_forward(p.pawn);
    let ball = spawn_entity("entities/ball.soxentity", at[0] + ahead[0] * 0.6, at[1] + 0.4, at[2] + ahead[2] * 0.6);
    net_replicate(ball);
    // The scripts on the player show the arm, on every computer.
    net_send_entity(p.pawn, "threw");
    send(p.pawn, "threw");
    this.balls.push(#{ e: ball, by: key, way: [ahead[0] * 16.0, 2.5, ahead[2] * 16.0] });
}

fn fly(dt) {
    let flying = [];
    for ball in this.balls {
        let way = this.fly_one(ball, dt);
        if way != () { flying.push(#{ e: ball.e, by: ball.by, way: way }); }
    }
    this.balls = flying;
}

// How fast it goes on, () when its flight is over.
fn fly_one(ball, dt) {
    let at = get_translation(ball.e);
    let way = ball.way;
    // In short steps: on a slow computer it would pass through a player
    // between one frame and the next.
    let steps = (18.0 * dt / 0.3).ceiling().max(1.0);
    let step = dt / steps;
    for i in 0..steps.to_int() {
        way[1] -= 9.8 * step;
        let speed = sqrt(way[0] * way[0] + way[1] * way[1] + way[2] * way[2]);
        let hit = this.who_is_at(at, ball.by);
        if hit != "" { this.hurt(hit, ball.by, way); }
        if hit != "" || raycast(at[0], at[1], at[2], way[0], way[1], way[2], speed * step + 0.15) != () {
            despawn(ball.e);
            return;
        }
        for axis in 0..3 { at[axis] += way[axis] * step; }
    }
    set_translation(ball.e, at[0], at[1], at[2]);
    way
}

fn who_is_at(at, but_not) {
    for key in this.players.keys() {
        if key == but_not { continue; }
        let p = get_translation(this.players[key].pawn);
        let dx = p[0] - at[0];
        let dz = p[2] - at[2];
        if dx * dx + dz * dz < 0.36 && at[1] > p[1] - 1.0 && at[1] < p[1] + 1.0 { return key; }
    }
    ""
}

fn hurt(key, by, way) {
    let p = this.players[key];
    p.hp -= damage();
    // The scripts on the player hear it, on every computer.
    net_send_entity(p.pawn, "hit");
    send(p.pawn, "flash");
    if p.hp > 0 {
        mover_impulse(p.pawn, way[0] * 0.35, 0.0, way[2] * 0.35, 0.3);
    } else {
        p.hp = 100;
        set_translation(p.pawn, p.start[0], 1.0, p.start[1]);
        if by in this.players {
            this.players[by].wins += 1;
            this.tell_all(this.players[by].name + " knocked out " + p.name);
        }
    }
    this.players[key] = p;
    this.show_board();
}

// -- Coins: a bag only its owner sees --------------------------------------

fn collect(dt) {
    for i in 0..this.coins.len() {
        let coin = this.coins[i];
        if coin.e == 0 {
            coin.wait -= dt;
            if coin.wait <= 0.0 {
                coin.e = spawn_entity("entities/coin.soxentity", coin.spot[0], 0.7, coin.spot[1]);
                net_replicate(coin.e);
            }
        } else {
            rotate(coin.e, 0.0, 1.0, 0.0, 120.0 * dt);
            let finder = this.who_is_at([coin.spot[0], 0.7, coin.spot[1]], "");
            if finder != "" {
                despawn(coin.e);
                coin.e = 0;
                coin.wait = 5.0;
                this.players[finder].coins += 1;
                this.show_bag(finder);
            }
        }
        this.coins[i] = coin;
    }
}

// -- What the players get to see -------------------------------------------

fn show_board() {
    let rows = this.players.values().map(|p| #{ name: p.name, color: p.color, hp: p.hp, wins: p.wins });
    data_set("board", rows);
    net_send("board", rows);
}

fn show_bag(key) {
    let coins = this.players[key].coins;
    if key == "0" { data_set("bag", coins); } else { net_send_to(parse_int(key), "bag", coins); }
}

fn tell_all(line) {
    let news = data_get("news", []);
    news.push(line);
    data_set("news", news);
    net_send("news", line);
}
