//! Renders the app icon (drawn in code, `src/icon.rs`) to PNG files at the sizes the program uses, so a change to
//! the design can be looked at instead of guessed:
//!
//! `cargo run -p nexus-app --example icon_preview -- target/shots/icon`

use std::path::PathBuf;

#[allow(dead_code)]
#[path = "../src/icon.rs"]
mod icon;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let dir = std::env::args_os()
        .nth(1)
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("target/shots/icon"));
    std::fs::create_dir_all(&dir)?;
    for n in [16u32, 24, 32, 48, 64, 128, 256] {
        let path = dir.join(format!("icon-{n}.png"));
        image::save_buffer(&path, &icon::rgba(n), n, n, image::ColorType::Rgba8)?;
        println!("{}", path.display());
    }
    Ok(())
}
