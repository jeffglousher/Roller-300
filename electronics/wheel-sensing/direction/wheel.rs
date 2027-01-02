//! Timestamped wheel measurement only. No GPIO, drive command, or arming code.
//! Use one event request for the two lines of each wheel, with a monotonic clock.
//! Both wheels use +X forward and the same X/Z head coordinates, independent of Y.
pub const TICKS_PER_TURN: i64 = 96;
pub const MIN_STEP_NS: u64 = 3_000_000;
pub const QUIET_NS: u64 = 375_000_000;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Fault {
    SequenceGap,
    NonMonotonicTime,
    ImpossibleTransition,
    EdgesTooClose,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Motion {
    Unknown,
    Forward,
    Reverse,
    Quiet,
    Fault(Fault),
}
#[derive(Clone, Copy, Debug)]
pub struct Sample {
    pub motion: Motion,
    pub signed_ticks: i64,
    pub last_edge_ns: Option<u64>,
    /// Signed speed estimate across the most recent 1..4 intervals.
    /// None while direction is uncertain. Quiet means no recent evidence, not verified rest.
    pub rpm: Option<f64>,
    pub intervals: usize,
}

pub struct Wheel {
    ab: u8,
    seq: u32,
    sign: i8,
    ticks: i64,
    /// Latest edge first. Five edge times span a whole optical cycle.
    edges: [u64; 5],
    used: usize,
    fault: Option<Fault>,
}
impl Wheel {
    /// Seed from a coherent sample with both A and B at rest. The first event must
    /// have sequence previous_seq+1. Discard old queues at reinitialization.
    pub fn new(a: bool, b: bool, previous_seq: u32) -> Self {
        Wheel {
            ab: ((a as u8) << 1) | b as u8,
            seq: previous_seq,
            sign: 0,
            ticks: 0,
            edges: [0; 5],
            used: 0,
            fault: None,
        }
    }
    /// Supply the two-bit state reconstructed from ordered edge events, not a
    /// delayed GPIO reread. Discontinuities latch until explicit reinitialization.
    pub fn edge(&mut self, time_ns: u64, seq: u32, a: bool, b: bool) -> Result<i8, Fault> {
        if let Some(f) = self.fault {
            return Err(f);
        }
        let ab = ((a as u8) << 1) | b as u8;
        // Positive order 00 -> 10 -> 11 -> 01 -> 00. Opposite order subtracts.
        let sign = match (self.ab, ab) {
            (0, 2) | (2, 3) | (3, 1) | (1, 0) => 1,
            (2, 0) | (3, 2) | (1, 3) | (0, 1) => -1,
            _ => 0,
        };
        let error = if self.seq.wrapping_add(1) != seq {
            Some(Fault::SequenceGap)
        } else if sign == 0 {
            Some(Fault::ImpossibleTransition)
        } else if self.used > 0 && time_ns <= self.edges[0] {
            Some(Fault::NonMonotonicTime)
        } else if self.used > 0 && time_ns - self.edges[0] < MIN_STEP_NS {
            Some(Fault::EdgesTooClose)
        } else {
            None
        };
        if let Some(f) = error {
            self.fault = Some(f);
            return Err(f);
        }
        if self.sign != sign || self.stale(time_ns) {
            self.used = 0
        }
        self.edges.rotate_right(1);
        self.edges[0] = time_ns;
        self.used = (self.used + 1).min(self.edges.len());
        self.ab = ab;
        self.seq = seq;
        self.sign = sign;
        self.ticks += i64::from(sign);
        Ok(sign)
    }

    /// Timeout is 3 recent mean intervals bounded by 40..375 ms. No driver authority.
    fn stale(&self, now: u64) -> bool {
        if self.used == 0 {
            return true;
        }
        let hi = self.edges[0];
        let timeout = if self.used < 2 {
            QUIET_NS
        } else {
            (3 * (hi - self.edges[self.used - 1]) / (self.used as u64 - 1))
                .clamp(40_000_000, QUIET_NS)
        };
        now.saturating_sub(hi) >= timeout
    }

    pub fn sample(&self, now_ns: u64) -> Sample {
        let mut s = Sample {
            motion: Motion::Unknown,
            signed_ticks: self.ticks,
            last_edge_ns: (self.used > 0).then_some(self.edges[0]),
            rpm: None,
            intervals: 0,
        };
        if let Some(f) = self.fault {
            s.motion = Motion::Fault(f)
        } else if self.used == 0 || now_ns < self.edges[0] {
            return s;
        } else if self.stale(now_ns) {
            s.motion = Motion::Quiet
        } else if self.used >= 2 {
            s.motion = if self.sign > 0 {
                Motion::Forward
            } else {
                Motion::Reverse
            };
            s.intervals = self.used - 1;
            let dt = (self.edges[0] - self.edges[s.intervals]) as f64;
            s.rpm =
                Some(self.sign as f64 * 60e9 * s.intervals as f64 / (TICKS_PER_TURN as f64 * dt));
        }
        s
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    const MS: u64 = 1_000_000;
    // Synthetic optical levels generated from the actual sector widths and head spacing.
    // phase in turns of a 15-degree optical period, advancing with forward movement.
    fn levels(p: f64, phase: f64, white: f64) -> (bool, bool) {
        (p.rem_euclid(1.) < white, (p - phase).rem_euclid(1.) < white)
    }
    #[test]
    fn geometry_speed_phase_sweep() {
        for rpm in [5., 10., 15., 30., 45., 60., 61.] {
            for sign in [-1., 1.] {
                for phase in [18.75 / 15., 18.25 / 15., 19.25 / 15.] {
                    for white in [0.45, 0.50, 0.55] {
                        for start in 0..16 {
                            let p0 = (start as f64 + 0.37) / 16.;
                            let (a, b) = levels(p0, phase, white);
                            let mut w = Wheel::new(a, b, 0);
                            let mut prev = (a, b);
                            let mut n = 0;
                            let mut err = 0.0_f64;
                            let mut worst_gap = 0;
                            // 8192 subdivisions per optical cycle. Up to 80 us timestamp offset.
                            for k in 1..=24 * 8192 {
                                let t = k as f64 / 8192.;
                                let cur = levels(p0 + sign * t, phase, white);
                                if cur == prev {
                                    continue;
                                }
                                n += 1;
                                let jitter = if n % 3 == 0 { 80_000 } else { 0 };
                                let ns = (t * 60e9 / (rpm * 24.)).round() as u64 + jitter;
                                worst_gap = worst_gap.max(ns - w.edges[0]);
                                assert_eq!(w.edge(ns, n, cur.0, cur.1), Ok(sign as i8));
                                let s = w.sample(ns);
                                if n == 1 {
                                    assert_eq!(s.motion, Motion::Unknown);
                                    assert_eq!(s.rpm, None)
                                } else {
                                    assert_eq!(
                                        s.motion,
                                        if sign > 0. {
                                            Motion::Forward
                                        } else {
                                            Motion::Reverse
                                        }
                                    );
                                    if n >= 5 {
                                        err = err.max((s.rpm.unwrap() - sign * rpm).abs() / rpm)
                                    }
                                }
                                prev = cur;
                            }
                            assert_eq!(n, 96);
                            assert_eq!(w.ticks, (96. * sign) as i64);
                            assert!(worst_gap < 200 * MS && err < 0.003);
                            let stopped = w.sample(w.edges[0] + QUIET_NS);
                            assert_eq!(stopped.motion, Motion::Quiet);
                            assert!(stopped.rpm.is_none());
                        }
                    }
                }
            }
        }
    }
    #[test]
    fn reverse_coast_and_restart() {
        let mut w = Wheel::new(false, false, 0);
        assert_eq!(w.sample(0).motion, Motion::Unknown);
        // Staggered acceleration, then coasting. There is no command input.
        for (k, (t, a, b)) in [
            (125, true, false),
            (230, true, true),
            (310, false, true),
            (360, false, false),
            (395, true, false),
            (435, true, true),
            (505, false, true),
            (640, false, false),
        ]
        .into_iter()
        .enumerate()
        {
            assert_eq!(w.edge(t * MS, k as u32 + 1, a, b), Ok(1));
            if k >= 1 {
                assert_eq!(w.sample(t * MS).motion, Motion::Forward)
            }
        }
        assert_eq!(w.edge(665 * MS, 9, false, true), Ok(-1));
        assert!(w.sample(665 * MS).rpm.is_none());
        assert_eq!(w.edge(790 * MS, 10, true, true), Ok(-1));
        assert_eq!(w.sample(790 * MS).rpm, Some(-5.));
        assert_eq!(w.sample(1165 * MS).motion, Motion::Quiet);
        w.edge(1600 * MS, 11, true, false).unwrap();
        assert_eq!(w.sample(1600 * MS).motion, Motion::Unknown);
        assert_eq!(w.sample(1600 * MS).signed_ticks, 5);
    }
    #[test]
    fn pivot_and_sequence_wrap() {
        let mut l = Wheel::new(false, false, u32::MAX);
        let mut r = Wheel::new(true, true, 22);
        l.edge(0, 0, true, false).unwrap();
        r.edge(0, 23, true, false).unwrap();
        l.edge(125 * MS, 1, true, true).unwrap();
        r.edge(125 * MS, 24, false, false).unwrap();
        assert_eq!(l.sample(125 * MS).rpm, Some(5.));
        assert_eq!(r.sample(125 * MS).rpm, Some(-5.));
    }
    #[test]
    fn missing_jump_bounce_and_clock() {
        for (ns, seq, a, b, reason) in [
            (21 * MS, 3, false, true, Fault::SequenceGap),
            (21 * MS, 2, false, true, Fault::ImpossibleTransition),
            (21 * MS, 2, true, false, Fault::ImpossibleTransition),
            (11 * MS, 2, false, false, Fault::EdgesTooClose),
            (10 * MS, 2, true, true, Fault::NonMonotonicTime),
            (8 * MS, 2, true, true, Fault::NonMonotonicTime),
        ] {
            let mut w = Wheel::new(false, false, 0);
            w.edge(10 * MS, 1, true, false).unwrap();
            assert_eq!(w.edge(ns, seq, a, b), Err(reason));
            assert_eq!(w.edge(30 * MS, 2, true, true), Err(reason));
            let s = w.sample(50 * MS);
            assert_eq!(s.motion, Motion::Fault(reason));
            assert!(s.rpm.is_none());
            assert_eq!(s.signed_ticks, 1);
        }
    }
    #[test]
    fn stuck_or_rocking_one_channel() {
        let mut w = Wheel::new(false, false, 0);
        for i in 1..=200 {
            let t = u64::from(i) * 20 * MS;
            w.edge(t, i, i % 2 == 1, false).unwrap();
            let s = w.sample(t);
            assert_eq!(s.motion, Motion::Unknown);
            assert!(s.rpm.is_none());
            assert_eq!(s.signed_ticks, i64::from(i % 2));
        }
    }
}
