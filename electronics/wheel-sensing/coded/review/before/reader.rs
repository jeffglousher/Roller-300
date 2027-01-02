//! Experimental one-input K23 wheel measurement. Pure computation, no drive authority.
//! Call edge for BOTH polarities, with kernel monotonic ns and per-line event sequence.
//! The first edge anchors time. No partial sector at startup is timed.
const CODE: &[u8] = include_bytes!("pattern.txt");
const N: i32 = 48;
const WIDTHS: [f64; 3] = [4.5, 7., 11.];
const LIMIT: f64 = 1.20;
const MAX_GAP: u64 = 480_000_000;
fn width(i: i32) -> f64 {
    WIDTHS[(CODE[i.rem_euclid(N) as usize] - b'0') as usize]
}
fn phase(i: i32) -> f64 {
    (0..i).map(width).sum()
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Side {
    Left,
    Right,
}
impl Side {
    // Direction of the code sampled by a stationary head when rolling forward.
    fn forward(self) -> i32 {
        match self {
            Side::Left => -1,
            Side::Right => 1,
        }
    }
}
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum State {
    Unknown,
    Tentative,
    Tracking,
    Quiet,
    Discontinuity,
}
#[derive(Debug, Clone, Copy)]
pub struct Sample {
    pub state: State,
    /// Vehicle-forward positive. None means insufficient evidence, including at rest.
    pub forward: Option<bool>,
    pub rpm: Option<f64>,
    /// Forward-positive angle at the LAST detected boundary, relative to printed zero.
    pub angle_deg: Option<f64>,
    /// Travel since the first edge of this uninterrupted acquisition. Never bridge gaps.
    pub travel_deg: Option<f64>,
    pub start_ns: Option<u64>,
    pub last_ns: Option<u64>,
}
#[derive(Debug, Clone, Copy)]
struct Edge {
    ns: u64,
    seq: u32,
    white: bool,
}

#[derive(Debug, Clone, Copy)]
struct Fit {
    boundary: i32,
    step: i32,
    span: f64,
    rpm: f64,
}

pub struct Reader {
    side: Side,
    last: Option<Edge>,
    dt: [u64; 5],
    n: usize,
    locked: Option<Fit>,
    guess: Option<i32>,
    travel: f64,
    start: u64,
    broken: bool,
    ignore_through: Option<u64>,
}
impl Reader {
    pub fn new(side: Side) -> Self {
        assert!(CODE.len() >= 48 && CODE[..48].iter().all(|b| (b'0'..=b'2').contains(b)));
        assert!(CODE[48..].iter().all(u8::is_ascii_whitespace));
        assert_eq!(phase(N), 360.);
        Reader {
            side,
            last: None,
            dt: [0; 5],
            n: 0,
            locked: None,
            guess: None,
            travel: 0.,
            start: 0,
            broken: false,
            ignore_through: None,
        }
    }
    /// Stop using the current estimate when the drive requests a reversal or an
    /// external observer suspects slip or a direction change. Use the same clock
    /// as the events. The command never sets the sign of the next measurement.
    pub fn invalidate(&mut self, at_ns: u64) {
        let cutoff = at_ns
            .max(self.ignore_through.unwrap_or(0))
            .max(self.last.map_or(0, |e| e.ns));
        *self = Self::new(self.side);
        self.ignore_through = Some(cutoff);
    }
    fn anchor(&mut self, e: Edge, broken: bool) {
        self.last = Some(e);
        self.n = 0;
        self.locked = None;
        self.guess = None;
        self.travel = 0.;
        self.start = e.ns;
        self.broken = broken;
    }
    fn timeout(&self) -> u64 {
        // Allow a full long interval plus margin even if the most recent one was short.
        match self.locked {
            Some(m) => ((1.45e9 * 11. / (6. * m.rpm)) as u64).min(MAX_GAP),
            None => MAX_GAP,
        }
    }
    fn fit(&self, b: i32, step: i32) -> Option<Fit> {
        let mut span = 0.;
        let mut elapsed = 0.;
        let (mut lo, mut hi) = (f64::INFINITY, 0_f64);
        for k in 0..self.n {
            let deg = width(b - step * k as i32 - if step > 0 { 1 } else { 0 });
            let ns = self.dt[k] as f64;
            let scale = ns / deg;
            lo = lo.min(scale);
            hi = hi.max(scale);
            if hi > LIMIT * lo {
                return None;
            }
            elapsed += ns;
            span += deg;
        }
        let rpm = span * 1e9 / (6. * elapsed);
        if !(4.0..=70.0).contains(&rpm) {
            return None;
        }
        Some(Fit {
            boundary: b,
            step,
            span,
            rpm,
        })
    }
    pub fn edge(&mut self, ns: u64, seq: u32, white: bool) -> Sample {
        if let Some(cutoff) = self.ignore_through {
            if ns <= cutoff {
                return self.sample(cutoff);
            }
        }
        let e = Edge { ns, seq, white };
        let Some(last) = self.last else {
            self.anchor(e, false);
            return self.sample(ns);
        };
        let dt = ns.saturating_sub(last.ns);
        if seq != last.seq.wrapping_add(1)
            || last.white == white
            || dt < 7_000_000
            || dt >= self.timeout()
        {
            self.anchor(e, true);
            return self.sample(ns);
        }
        self.last = Some(e);
        self.broken = false;
        self.dt.rotate_right(1);
        self.dt[0] = dt;
        self.n = (self.n + 1).min(5);
        if self.n < 4 {
            return self.sample(ns);
        }
        // With continuous lock require exactly the next boundary. While searching,
        // all plausible fits must agree on direction. Position requires uniqueness.
        let mut count = 0;
        let mut dir = 0;
        let mut candidate = None;
        for step in [-1, 1] {
            for b in 0..N {
                if ((b % 2 == 0) == (step > 0)) != white {
                    continue;
                }
                if let Some(prev) = self.locked {
                    if step != prev.step || b != (prev.boundary + step).rem_euclid(N) {
                        continue;
                    }
                }
                if let Some(m) = self.fit(b, step) {
                    if count > 0 && step != dir {
                        self.anchor(e, true);
                        return self.sample(ns);
                    }
                    count += 1;
                    dir = step;
                    candidate = Some(m);
                }
            }
        }
        if count == 0 || self.guess.is_some_and(|s| s != dir) || (self.n == 5 && count != 1) {
            self.anchor(e, true);
            return self.sample(ns);
        }
        self.guess = Some(dir);
        if self.n == 5 {
            let m = candidate.unwrap();
            let sign = (dir * self.side.forward()) as f64;
            if self.locked.is_none() {
                self.travel = sign * m.span
            } else {
                self.travel += sign * width(m.boundary - if dir > 0 { 1 } else { 0 })
            }
            self.locked = Some(m);
        }
        self.sample(ns)
    }
    pub fn sample(&self, now_ns: u64) -> Sample {
        let mut s = Sample {
            state: State::Unknown,
            forward: None,
            rpm: None,
            angle_deg: None,
            travel_deg: None,
            start_ns: None,
            last_ns: self.last.map(|e| e.ns),
        };
        let Some(e) = self.last else { return s };
        if now_ns < e.ns {
            return s;
        }
        if now_ns - e.ns >= self.timeout() {
            s.state = State::Quiet;
            return s;
        }
        if self.broken {
            s.state = State::Discontinuity;
            return s;
        }
        if let Some(d) = self.guess {
            let sign = self.side.forward() * d;
            s.forward = Some(sign > 0);
            s.state = State::Tentative;
            if let Some(m) = self.locked {
                s.state = State::Tracking;
                s.start_ns = Some(self.start);
                s.angle_deg =
                    Some((phase(m.boundary) * self.side.forward() as f64).rem_euclid(360.));
                s.rpm = Some(sign as f64 * m.rpm);
                s.travel_deg = Some(self.travel);
            }
        }
        s
    }
}
#[cfg(test)]
#[path = "trials.rs"]
mod tests;
