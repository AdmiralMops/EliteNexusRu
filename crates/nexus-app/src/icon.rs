//! The app icon, drawn in code (no asset files): a lighthouse on the dark square with the light rim, on a
//! 64-unit grid. build.rs renders it into the Windows .ico (it includes this file); the app uses it for its window
//! and, on Linux, for the app-menu icons (desktop_entry.rs); macos_iconset.rs renders the same design for the Mac
//! bundle. The palette is the one the diamond used: dark navy, the orange accent and its light rim.
//!
//! Below 24 px the beams turn to mush, so those sizes get a bolder tower without them: the same mark, drawn to
//! survive a taskbar.

/// The dark square the mark sits on.
const BG: [f32; 4] = [12.0, 17.0, 24.0, 1.0];
/// The light rim of the square, as the diamond had.
const RIM: [f32; 4] = [255.0, 190.0, 110.0, 1.0];
/// The accent: the lantern room and the tower's bands.
const LAMP: [f32; 4] = [255.0, 140.0, 26.0, 1.0];
/// The tower and its roof.
const STONE: [f32; 4] = [214.0, 222.0, 232.0, 1.0];
/// The light leaving the lantern, warm and see-through so it reads as light, not as a shape.
const BEAM: [f32; 3] = [255.0, 190.0, 110.0];
/// The lantern's height, where the beams leave the tower.
const LANTERN: f32 = 25.5;

/// The beams: transparent near nothing, brightest at the lantern. `None` outside them.
fn beam(u: f32, v: f32) -> Option<f32> {
    let spread = 0.40;
    let fade = |d: f32| (0.08 + 0.50 * (1.0 - d / 20.0)).clamp(0.0, 1.0);
    if u > 8.0 && u < 28.0 {
        let d = 28.0 - u;
        if (v - LANTERN).abs() < d * spread {
            return Some(fade(d));
        }
    }
    if u > 36.0 && u < 56.0 {
        let d = u - 36.0;
        if (v - LANTERN).abs() < d * spread {
            return Some(fade(d));
        }
    }
    None
}

/// The design at a point of the 64-unit grid: RGB 0-255, alpha 0-1.
fn design(u: f32, v: f32) -> [f32; 4] {
    let c = 31.5;
    let edge = (u - c).abs().max((v - c).abs());
    if edge >= 30.0 {
        return [0.0, 0.0, 0.0, 0.0];
    }
    if edge >= 29.0 {
        return RIM;
    }
    if let Some(a) = beam(u, v) {
        return [BEAM[0], BEAM[1], BEAM[2], a];
    }
    // The rock the lighthouse stands on.
    if (50.0..=53.0).contains(&v) && (16.0..=48.0).contains(&u) {
        return STONE;
    }
    // The tower: tapered, with two orange bands, so the silhouette reads.
    let half = 4.0 + (v - 30.0).max(0.0) * 0.16;
    if (30.0..=50.0).contains(&v) && (u - 32.0).abs() <= half {
        let band = (34.0..36.5).contains(&v) || (43.0..45.5).contains(&v);
        return if band { LAMP } else { STONE };
    }
    // The gallery under the lantern, the lantern room itself and its roof.
    if (28.0..=30.0).contains(&v) && (u - 32.0).abs() <= 6.0 {
        return RIM;
    }
    if (23.0..=28.0).contains(&v) && (u - 32.0).abs() <= 4.5 {
        return LAMP;
    }
    if (17.0..=23.0).contains(&v) && (u - 32.0).abs() <= (v - 17.0) * 0.9 {
        return STONE;
    }
    BG
}

/// The same mark for the small sizes (16, 20, 24 px): a bolder tower, no beams.
fn design_small(u: f32, v: f32) -> [f32; 4] {
    let c = 31.5;
    let edge = (u - c).abs().max((v - c).abs());
    if edge >= 30.0 {
        return [0.0, 0.0, 0.0, 0.0];
    }
    if edge >= 28.5 {
        return RIM;
    }
    if (52.0..=55.0).contains(&v) && (u - 32.0).abs() <= 12.0 {
        return STONE;
    }
    let half = 5.0 + (v - 30.0).max(0.0) * 0.17;
    if (30.0..=52.0).contains(&v) && (u - 32.0).abs() <= half {
        let band = (35.0..38.0).contains(&v) || (44.0..47.0).contains(&v);
        return if band { LAMP } else { STONE };
    }
    if (27.0..=30.0).contains(&v) && (u - 32.0).abs() <= 6.5 {
        return RIM;
    }
    if (21.0..=27.0).contains(&v) && (u - 32.0).abs() <= 5.0 {
        return LAMP;
    }
    if (15.0..=21.0).contains(&v) && (u - 32.0).abs() <= (v - 15.0) * 0.8 {
        return STONE;
    }
    BG
}

/// One pixel of an `n`×`n` rendering, 4×4 supersampled (RGBA).
pub fn pixel(n: u32, x: u32, y: u32) -> [u8; 4] {
    const S: u32 = 4;
    let design: fn(f32, f32) -> [f32; 4] = if n <= 24 { design_small } else { design };
    let scale = 64.0 / n as f32;
    let mut acc = [0.0f32; 4];
    for sy in 0..S {
        for sx in 0..S {
            let u = (x as f32 + (sx as f32 + 0.5) / S as f32) * scale;
            let v = (y as f32 + (sy as f32 + 0.5) / S as f32) * scale;
            let [r, g, b, a] = design(u, v);
            acc[0] += r * a;
            acc[1] += g * a;
            acc[2] += b * a;
            acc[3] += a;
        }
    }
    let k = (S * S) as f32;
    let alpha = acc[3] / k;
    if alpha <= 0.0 {
        return [0, 0, 0, 0];
    }
    // Un-premultiply.
    let ch = |i: usize| (acc[i] / acc[3]).round().clamp(0.0, 255.0) as u8;
    [ch(0), ch(1), ch(2), (alpha * 255.0).round() as u8]
}

/// An `n`×`n` RGBA rendering, rows top to bottom.
pub fn rgba(n: u32) -> Vec<u8> {
    (0..n).flat_map(|y| (0..n).flat_map(move |x| pixel(n, x, y))).collect()
}
