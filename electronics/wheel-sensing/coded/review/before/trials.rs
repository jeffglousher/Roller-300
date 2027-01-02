use super::*;
const MS: u64 = 1_000_000;
// Independent reference. Coordinates of radial faces measured on the saved CAD
// mesh, in half degrees. The Python verifier also checks these against the STL.
const FACES: [i32; 49] = [
    0, 9, 31, 45, 59, 68, 77, 99, 108, 130, 144, 153, 175, 197, 211, 220, 229, 251, 265, 287, 301,
    310, 332, 346, 360, 374, 383, 405, 419, 433, 442, 451, 473, 487, 496, 518, 540, 554, 568, 577,
    599, 613, 635, 649, 658, 667, 676, 698, 720,
];
fn pos(b: i32) -> f64 {
    FACES[b.rem_euclid(48) as usize] as f64 / 2.
}
fn length(b: i32, d: i32) -> f64 {
    ((pos(b + d) - pos(b)) * d as f64).rem_euclid(360.)
}
fn enters_white(b: i32, d: i32) -> bool {
    (b + if d < 0 { 1 } else { 0 }).rem_euclid(2) == 0
}

#[test]
fn full_turns() {
    let mut worst = 0f64;
    let mut turns = 0;
    for side in [Side::Left, Side::Right] {
        for d in [-1, 1] {
            let hand = if side == Side::Right { 1 } else { -1 };
            let sign = d * hand;
            for first in 0..48 {
                for rpm in [5., 10., 15., 20., 30., 45., 60.] {
                    for bias in [-0.20, 0., 0.20] {
                        let mut r = Reader::new(side);
                        let mut ns = 0f64;
                        let mut travel = 0.;
                        for k in 0..=48 {
                            let b = first + d * k;
                            let white = enters_white(b, d);
                            let jitter = if k % 3 == 2 { 80_000. } else { 0. };
                            let s = r.edge(
                                (ns + jitter).round() as u64,
                                (k as u32).wrapping_sub(3),
                                white,
                            );
                            if k < 4 {
                                assert_eq!(s.forward, None);
                            } else {
                                assert_eq!(s.forward, Some(sign > 0));
                            }
                            if k < 5 {
                                assert!(
                                    s.travel_deg.is_none()
                                        && s.rpm.is_none()
                                        && s.angle_deg.is_none()
                                );
                            } else {
                                assert_eq!(s.state, State::Tracking);
                                assert_eq!(s.start_ns, Some(0));
                                assert_eq!(
                                    s.angle_deg,
                                    Some((pos(b) * hand as f64).rem_euclid(360.))
                                );
                                assert_eq!(s.travel_deg, Some(travel * sign as f64));
                                let delta = (s.rpm.unwrap() - rpm * sign as f64).abs() / rpm;
                                worst = worst.max(delta);
                            }
                            if k < 48 {
                                let deg = length(b, d);
                                travel += deg;
                                ns += 1e9 * (deg + if white { bias } else { -bias }) / (6. * rpm);
                            }
                        }
                        assert_eq!(travel, 360.);
                        assert_eq!(r.sample(ns as u64 + 500 * MS).state, State::Quiet);
                        turns += 1;
                    }
                }
            }
        }
    }
    println!("steady turns={turns} max_relative_rpm_error={worst:.6}");
    assert_eq!(turns, 4032);
    assert!(worst < 0.012);
}

fn feed(r: &mut Reader, first: i32, d: i32, seq: u32, t: u64, n: i32) -> (u64, Sample) {
    let mut now = t;
    let mut s = r.edge(t, seq, enters_white(first, d));
    for j in 0..n {
        let b = first + j * d;
        now += (length(b, d) * 1e9 / 120.).round() as u64;
        s = r.edge(now, seq + (j + 1) as u32, enters_white(b + d, d));
    }
    (now, s)
}

#[test]
fn gap_jump_repeat_chatter_and_restart() {
    for (seq, white, dt) in [
        (11, true, 45),
        (10, true, 45),
        (9, false, 45),
        (9, true, 2),
        (9, true, 0),
        (9, true, 505),
    ] {
        let mut r = Reader::new(Side::Right);
        let (t, s) = feed(&mut r, 0, 1, 0, 0, 8);
        assert_eq!(s.state, State::Tracking);
        let s = r.edge(t + dt * MS, seq, white);
        assert!(s.rpm.is_none() && s.travel_deg.is_none() && s.forward.is_none());
        assert_eq!(s.state, State::Discontinuity);
        let (t2, s2) = feed(&mut r, 12, -1, seq + 1, t + 1001 * MS, 5);
        assert_eq!(s2.forward, Some(false));
        assert_eq!(s2.start_ns, Some(t + 1001 * MS));
        assert_eq!(r.sample(t2 + 500 * MS).state, State::Quiet);
        assert_eq!(r.sample(t2 + 500 * MS).angle_deg, None);
    }
    let mut r = Reader::new(Side::Left);
    for i in 0..192_u32 {
        assert_eq!(r.edge(i as u64 * 40 * MS, i, i % 2 == 0).forward, None);
    }
}

#[test]
fn gradual_speed_changes() {
    let mut estimates = 0;
    for start in 0..48 {
        for d in [-1, 1] {
            let mut r = Reader::new(Side::Right);
            let mut ns = 0f64;
            for k in 0..=96 {
                let b = start + k * d;
                let s = r.edge(ns.round() as u64, k as u32, enters_white(b, d));
                if k >= 5 {
                    assert_eq!(s.forward, Some(d == 1));
                    assert_eq!(s.angle_deg, Some(pos(b)));
                    estimates += 1;
                }
                let rpm = 15. * 1.03_f64.powi(k.min(96 - k));
                ns += 1e9 * length(b, d) / (6. * rpm);
            }
        }
    }
    println!("ramp estimates={estimates}");
}

// A reversal inside a sector crosses the same boundary twice. It can temporarily
// imitate forward travel. Record such cases explicitly instead of assuming instant loss.
#[test]
fn reversal_stress() {
    let (mut cases, mut stale, mut latest, mut wrong_relock) = (0, 0, 0, 0);
    for start in 0..48 {
        for d in [-1, 1] {
            for part in 1..20 {
                let mut r = Reader::new(Side::Right);
                let (mut ns, last) = feed(&mut r, start - 8 * d, d, 0, 0, 8);
                assert_eq!(last.forward, Some(d > 0));
                ns += (1e9 * length(start, d) / 120. * (part as f64 / 10.)).round() as u64;
                let mut locked = false;
                let mut lost = false;
                for k in 0..=16 {
                    let b = start - d * k;
                    let s = r.edge(ns, 9 + k as u32, enters_white(b, -d));
                    if s.state != State::Tracking {
                        lost = true;
                    }
                    if let Some(angle) = s.angle_deg {
                        if angle != pos(b) || s.forward != Some(d < 0) {
                            if lost {
                                wrong_relock += 1;
                            }
                            stale += 1;
                            latest = latest.max(k + 1);
                        } else {
                            locked = true;
                        }
                    }
                    ns += (1e9 * length(b, -d) / 120.).round() as u64;
                }
                assert!(locked);
                cases += 1;
            }
        }
    }
    println!("reversals={cases} misleading_tracking_samples={stale} last_misleading_edge={latest} wrong_relock={wrong_relock}");
    assert_eq!(wrong_relock, 0);
    assert!(latest < 8);
}

#[test]
fn loss_of_complete_pulse() {
    let mut held = 0;
    for b in 0..48 {
        for d in [-1, 1] {
            let mut r = Reader::new(Side::Right);
            let (ns, _) = feed(&mut r, b - 8 * d, d, 0, 0, 8);
            let mut t = ns;
            for k in 0..3 {
                t += (1e9 * length(b + k * d, d) / 120.).round() as u64;
            }
            // Physical loss of a complete white or dark pulse, no GPIO sequence gap.
            let s = r.edge(t, 9, enters_white(b + 3 * d, d));
            if s.state == State::Tracking {
                held += 1;
            }
        }
    }
    println!("dropped_pulse_cases=96 still_tracking={held}");
    assert_eq!(held, 0);
}

#[test]
fn reversal_request_clears_estimate_without_predicting_sign() {
    let mut count = 0;
    for side in [Side::Left, Side::Right] {
        for b in 0..48 {
            for d in [-1, 1] {
                for next in [d, -d] {
                    let mut r = Reader::new(side);
                    let (last, before) = feed(&mut r, b - 8 * d, d, 0, 0, 8);
                    assert_eq!(before.state, State::Tracking);
                    let cutoff = last + 10 * MS;
                    r.invalidate(cutoff);
                    let s = r.sample(cutoff);
                    assert_eq!(s.state, State::Unknown);
                    assert!(
                        s.travel_deg.is_none()
                            && s.angle_deg.is_none()
                            && s.forward.is_none()
                            && s.rpm.is_none()
                    );
                    // The driver still had two events queued when the command changed.
                    for k in 0..=1 {
                        let s = r.edge(cutoff - (1 - k) * MS, 9 + k as u32, k == 0);
                        assert!(s.last_ns.is_none() && s.forward.is_none());
                    }
                    // A wheel may either coast or actually reverse. Reacquire from edges.
                    let mut t = cutoff + 45 * MS;
                    let anchor = t;
                    let first = if next == d { b + d } else { b };
                    for k in 0..=5 {
                        let p = first + k * next;
                        let s = r.edge(t, 11 + k as u32, enters_white(p, next));
                        if k < 4 {
                            assert!(s.forward.is_none())
                        } else {
                            assert_eq!(s.forward, Some((side == Side::Right) == (next == 1)))
                        }
                        if k < 5 {
                            assert_eq!(s.rpm, None)
                        } else {
                            assert_eq!(s.state, State::Tracking);
                            assert_eq!(s.start_ns, Some(anchor));
                            assert_eq!(
                                s.angle_deg,
                                Some(if side == Side::Right {
                                    pos(p)
                                } else {
                                    (-pos(p)).rem_euclid(360.)
                                })
                            );
                        }
                        t += (1e9 * length(p, next) / 120.).round() as u64;
                    }
                    count += 1;
                }
            }
        }
    }
    println!("command_changes={count}");
    assert_eq!(count, 384);
}

#[test]
fn reversal_after_several_turns_does_not_join_segments() {
    let mut r = Reader::new(Side::Left);
    let (end, old) = feed(&mut r, 24, -1, 1, 0, 3 * 48);
    assert_eq!(old.travel_deg, Some(1080.));
    r.invalidate(end);
    let (end, new) = feed(&mut r, 24, 1, 146, end + 45 * MS, 2 * 48);
    assert_eq!(new.travel_deg, Some(-720.));
    assert_eq!(old.angle_deg, new.angle_deg);
    assert_eq!(r.sample(end + 500 * MS).travel_deg, None);
}
