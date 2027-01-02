//! Compare frozen and revised readers on identical traces from measured radial faces.
//! Offline only. Run via verify.py. No wheels or other devices are accessed.
#[allow(dead_code)]
#[path = "../reader.rs"]
mod new;
#[allow(dead_code)]
#[path = "before/reader.rs"]
mod old;

#[derive(Default)]
struct Errors {
    edges: usize,
    old_hits: usize,
    new_hits: usize,
    old_wrong: usize,
    new_wrong: usize,
    pairs: usize,
    old_speed: f64,
    new_speed: f64,
    polls: usize,
    old_angle: f64,
    new_angle: f64,
}
fn dist(a: f64, b: f64) -> f64 {
    ((a - b + 180.).rem_euclid(360.) - 180.).abs()
}
fn edge(i: i32) -> usize {
    i.rem_euclid(48) as usize
}
fn period(a: f64, b: f64, s: i32) -> f64 {
    ((b - a) * s as f64).rem_euclid(360.)
}

fn compare(f: &[f64], start: i32, d: i32, v0: f64, v1: f64, bias: f64, stats: &mut Errors) {
    let mut a = old::Reader::new(old::Side::Right);
    let mut b = new::Reader::new(new::Side::Right);
    // Time is integrated for constant angular acceleration over the full turn.
    // A fixed per-boundary mechanical error combines with alternating threshold bias.
    let offset = |i: usize| {
        let side = if i % 2 == 0 { -1. } else { 1. };
        side * bias / 2. + 0.06 * ((i * 11) as f64 * std::f64::consts::TAU / 48.).sin()
    };
    let mut ns = 1e9;
    let mut x = 0.;
    let accel = (v1 * v1 - v0 * v0) / 120.; // rpm/s. v^2-v0^2 = acceleration * degrees/3.
    let mut last: Option<(f64, f64, f64)> = None;
    for k in 0..=48 {
        let i = edge(start + d * k);
        let v = (v0 * v0 + accel * x / 3_f64).sqrt();
        let noise = (((k * 7 + start * 11).rem_euclid(17) - 8) * 10_000) as f64;
        let t = (ns + noise).round() as u64;
        let white = (i % 2 == 0) == (d == 1);
        let at = f[i] + offset(i);
        if let Some((prev_ns, prev_angle, prev_v)) = last {
            for q in [0.25, 0.5, 0.75] {
                let dt = q * (ns - prev_ns) / 1e9;
                let ts = (prev_ns + dt * 1e9).round() as u64;
                let angle = prev_angle + d as f64 * (prev_v * 6. * dt + 3. * accel * dt * dt);
                if let (Some(m), Some(n)) = (a.sample(ts).angle_deg, b.sample(ts).projected_deg) {
                    stats.polls += 1;
                    stats.old_angle += dist(angle, m);
                    stats.new_angle += dist(angle, n);
                }
            }
        }
        let before = a.edge(t, k as u32, white);
        let after = b.edge(t, k as u32, white);
        if k >= 5 {
            stats.edges += 1;
            if let Some(r) = before.rpm {
                stats.old_hits += 1;
                stats.old_wrong +=
                    usize::from(before.angle_deg != Some(f[i]) || r.signum() != d as f64);
            }
            if let Some(r) = after.rpm {
                stats.new_hits += 1;
                stats.new_wrong +=
                    usize::from(after.angle_deg != Some(f[i]) || r.signum() != d as f64);
            }
            if let (Some(r), Some(p)) = (before.rpm, after.rpm) {
                stats.pairs += 1;
                stats.old_speed += (r - d as f64 * v).abs();
                stats.new_speed += (p - d as f64 * v).abs();
            }
        }
        if k == 48 {
            break;
        }
        last = Some((ns, at, v));
        let j = edge(i as i32 + d);
        let deg = period(at, f[j] + offset(j), d);
        x += deg;
        let end = (v0 * v0 + accel * x / 3.).sqrt();
        ns += 1e9 * deg / (3. * (v + end));
    }
}

fn reversals(f: &[f64]) {
    for (label, starts) in [("established", vec![8]), ("mixed", vec![1, 2, 3, 4])] {
        let (mut cases, mut bad_a, mut bad_b, mut hold_bad, mut lost) = (0, 0, 0, 0, 0);
        let (mut wrong_case_a, mut wrong_case_b) = (0, 0);
        for initial in starts {
            for i in 0..48 {
                for d in [-1, 1] {
                    for part in 1..20 {
                        let mut a = old::Reader::new(old::Side::Right);
                        let mut b = new::Reader::new(new::Side::Right);
                        let mut h = new::Reader::new(new::Side::Right);
                        h.hold(0);
                        let mut t = 1_000_000_000_u64;
                        for k in 0..=initial {
                            let j = edge(i + (k - initial) * d);
                            let white = (j % 2 == 0) == (d > 0);
                            a.edge(t, k as u32, white);
                            b.edge(t, k as u32, white);
                            if h.edge(t, k as u32, white).rpm.is_some() {
                                hold_bad += 1
                            }
                            let q = if k == initial { part as f64 / 10. } else { 1. };
                            t += (q * 1e9 * period(f[j], f[edge(j as i32 + d)], d) / 120.).round()
                                as u64;
                        }
                        h.invalidate(t - 1);
                        let mut recovered = false;
                        let (mut wrong_a, mut wrong_b) = (false, false);
                        for k in 0..=16 {
                            let j = edge(i - d * k);
                            let white = (j % 2 == 0) == (d < 0);
                            let seq = (initial + k + 1) as u32;
                            let x = a.edge(t, seq, white);
                            let y = b.edge(t, seq, white);
                            let z = h.edge(t, seq, white);
                            if x.rpm.is_some()
                                && (x.angle_deg != Some(f[j]) || x.forward != Some(d < 0))
                            {
                                bad_a += 1;
                                wrong_a = true
                            }
                            if y.rpm.is_some()
                                && (y.angle_deg != Some(f[j]) || y.forward != Some(d < 0))
                            {
                                bad_b += 1;
                                wrong_b = true
                            }
                            if z.rpm.is_some()
                                && (z.angle_deg != Some(f[j]) || z.forward != Some(d < 0))
                            {
                                hold_bad += 1
                            }
                            if k == 16 {
                                recovered = z.angle_deg == Some(f[j])
                                    && z.forward == Some(d < 0)
                                    && y.angle_deg == Some(f[j])
                                    && y.forward == Some(d < 0)
                            }
                            t += (1e9 * period(f[j], f[edge(j as i32 - d)], -d) / 120.).round()
                                as u64;
                        }
                        wrong_case_a += usize::from(wrong_a);
                        wrong_case_b += usize::from(wrong_b);
                        if !recovered {
                            lost += 1
                        }
                        cases += 1;
                    }
                }
            }
        }
        println!("{label} {cases} {wrong_case_a} {wrong_case_b} {bad_a} {bad_b} {hold_bad} {lost}");
    }
}

fn main() {
    let f: Vec<_> = std::env::args()
        .nth(1)
        .unwrap()
        .split(',')
        .map(|s| s.parse::<f64>().unwrap())
        .collect();
    assert_eq!(f.len(), 48);
    reversals(&f);
    for (name, speeds) in [
        ("steady", vec![(5., 5.), (30., 30.), (60., 60.)]),
        ("ramp", vec![(24., 42.), (42., 24.)]),
        ("hard", vec![(12., 54.), (54., 12.)]),
        ("offset", vec![(30., 30.)]),
    ] {
        let mut stats = Errors::default();
        let biases = if name == "offset" {
            vec![-0.45, 0.45]
        } else {
            vec![-0.2, 0., 0.2]
        };
        for (v0, v1) in speeds {
            for start in 0..48 {
                for d in [-1, 1] {
                    for bias in &biases {
                        compare(&f, start, d, v0, v1, *bias, &mut stats)
                    }
                }
            }
        }
        println!(
            "{} {} {} {} {} {} {} {:.6} {:.6} {} {:.6} {:.6}",
            name,
            stats.edges,
            stats.old_hits,
            stats.new_hits,
            stats.old_wrong,
            stats.new_wrong,
            stats.pairs,
            stats.old_speed / stats.pairs.max(1) as f64,
            stats.new_speed / stats.pairs.max(1) as f64,
            stats.polls,
            stats.old_angle / stats.polls.max(1) as f64,
            stats.new_angle / stats.polls.max(1) as f64
        );
    }
}
