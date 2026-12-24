// Pictures of the square in every kind of weather.
const TIMEOUT = 600;
const WINDOW = [960, 540];

fn picture(name, kind, hour, wet, white) {
    tap("p");
    set_time_of_day(hour);
    set_weather(kind, 0.1);
    wait(0.4);
    set_wetness(wet);
    set_snow_cover(white);
    wait(0.6);
    set_wetness(wet);
    set_snow_cover(white);
    screenshot(name, #{ settle: 24 });
}

fn test_clear_afternoon() { picture("clear-afternoon", "Cloudy", 15.5, 0.0, 0.0); }
fn test_rain_at_dusk() { picture("rain-at-dusk", "Rain", 19.1, 1.0, 0.0); }
fn test_snow_at_dusk() { picture("snow-at-dusk", "Snow", 19.05, 0.0, 1.0); }
fn test_storm_at_night() { picture("storm-at-night", "Storm", 19.4, 1.0, 0.0); }
