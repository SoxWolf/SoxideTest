// Pictures of the market in every language. Without a graphics card one takes
// minutes: run them one by one, `soxide-editor test languages-demo test_hindi`.
const TIMEOUT = 1500;
const WINDOW = [1280, 720];

fn picture(code) {
    set_language(code);
    wait(1.2);
    screenshot("market-" + code, #{ settle: 12 });
}

fn test_english() { picture("en"); }
fn test_italian() { picture("it"); }
fn test_japanese() { picture("ja"); }
fn test_arabic() { picture("ar"); }
fn test_hindi() { picture("hi"); }
