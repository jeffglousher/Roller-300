//! One K23 reader, both signal levels. All timestamps use the same monotonic clock.
//! Measurement only. Missing/ambiguous evidence is never a stop or motion command.
const CODE: &[u8] = include_bytes!("pattern.txt");
const N: i32 = 48;
const WIDTHS: [f64; 3] = [4.5, 7., 11.];
const LIMIT: f64 = 1.20;
const MAX_GAP: u64 = 480_000_000;
const HISTORY: usize = 8;
// Degrees redistributed from each dark interval to the adjacent light interval.
// Wider alternatives can veto a reading but cannot themselves authorize it.
const ACCEPT: f64 = 0.50;
const CHALLENGE: f64 = 1.50;

fn width(i: i32) -> f64 {
    WIDTHS[(CODE[i.rem_euclid(N) as usize] - b'0') as usize]
}
fn phase(i: i32) -> f64 {
    (0..i).map(width).sum()
}
fn color(i: i32) -> f64 {
    if i % 2 == 0 {
        1.
    } else {
        -1.
    }
}

#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Side {
    Left,
    Right,
}
impl Side {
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
    Held,
}
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Issue {
    Clock,
    Sequence,
    Level,
    Chatter,
    Overdue,
    Pattern,
    Polarity,
    Distortion,
    Ambiguous,
    Prediction,
}
#[derive(Debug, Clone, Copy)]
pub struct Sample {
    pub state: State,
    pub issue: Option<Issue>,
    pub forward: Option<bool>,
    /// Diagnostic only. Can be wrong while acquiring. Never a direction measurement.
    pub direction_hint: Option<bool>,
    pub rpm: Option<f64>,
    /// Last observed crossing relative to printed zero, vehicle forward positive.
    pub angle_deg: Option<f64>,
    /// Optional display estimate, never used to count, lock, detect a stall or bridge a gap.
    pub projected_deg: Option<f64>,
    /// Discrete angular travel from the first edge of this uninterrupted segment.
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
    bias: f64,
    trend: f64,
    usable: bool,
    polarity_ok: bool,
}
impl Fit {
    fn next(&self) -> i32 {
        self.boundary - if self.step < 0 { 1 } else { 0 }
    }
    fn next_time(&self) -> f64 {
        (width(self.next()) + self.bias * color(self.next())) * 1e9 / (6. * self.rpm)
    }
}

pub struct Reader {
    side: Side,
    last: Option<Edge>,
    dt: [u64; HISTORY],
    n: usize,
    locked: Option<Fit>,
    guess: Option<i32>,
    travel: f64,
    start: u64,
    issue: Option<Issue>,
    watermark: u64,
    cutoff: Option<u64>,
    held: bool,
}

impl Reader {
    pub fn new(side: Side) -> Self {
        assert!(CODE.len() >= 48 && CODE[..48].iter().all(|b| (b'0'..=b'2').contains(b)));
        assert!(CODE[48..].iter().all(u8::is_ascii_whitespace));
        assert_eq!(phase(N), 360.);
        Self {
            side,
            last: None,
            dt: [0; HISTORY],
            n: 0,
            locked: None,
            guess: None,
            travel: 0.,
            start: 0,
            issue: None,
            watermark: 0,
            cutoff: None,
            held: false,
        }
    }
    /// Drop old samples and release a hold. Never use command sign as evidence.
    pub fn invalidate(&mut self, at_ns: u64) {
        let cutoff = at_ns.max(self.watermark);
        *self = Self::new(self.side);
        self.watermark = cutoff;
        self.cutoff = Some(cutoff);
    }
    /// Inhibit reporting throughout a known maneuver. Release with invalidate.
    pub fn hold(&mut self, at_ns: u64) {
        self.invalidate(at_ns);
        self.held = true;
    }
    fn anchor(&mut self, e: Edge, issue: Option<Issue>) -> Sample {
        self.last = Some(e);
        self.n = 0;
        self.locked = None;
        self.guess = None;
        self.travel = 0.;
        self.start = e.ns;
        self.issue = issue;
        self.report(e.ns)
    }
    fn timeout(&self) -> u64 {
        match self.locked {
            Some(m) => ((1.25 * m.next_time()) as u64).min(MAX_GAP),
            None => MAX_GAP,
        }
    }
    // Intersect all feasible bias ranges instead of guessing bias per sector.
    // For times t, widths w and colors c, the ratio constraint means
    // t_i (w_j+c_j*x) <= LIMIT * t_j (w_i+c_i*x). Widths stay positive.
    fn fit(&self, b: i32, d: i32, len: usize, white: bool) -> Option<Fit> {
        let ix = |k: usize| b - d * k as i32 - if d > 0 { 1 } else { 0 };
        let mut lo = -CHALLENGE;
        let mut hi = CHALLENGE;
        let mut span = 0.;
        for i in 0..len {
            span += width(ix(i));
            for j in 0..len {
                // Apply the spread limit within every five-interval window. A
                // longer history can cover a larger overall change in speed.
                if i == j || i.abs_diff(j) > 4 {
                    continue;
                }
                let t = self.dt[i] as f64;
                let u = LIMIT * self.dt[j] as f64;
                let a = t * color(ix(j)) - u * color(ix(i));
                let rhs = u * width(ix(i)) - t * width(ix(j));
                if a > 0. {
                    hi = hi.min(rhs / a)
                } else if a < 0. {
                    lo = lo.max(rhs / a)
                } else if rhs < 0. {
                    return None;
                }
                if lo > hi + 1e-9 {
                    return None;
                }
            }
        }
        // Time same-color edges in pairs. Constant light/dark threshold bias cancels.
        let pair = |k: usize| {
            let ns = (self.dt[k] + self.dt[k + 1]) as f64;
            ((width(ix(k)) + width(ix(k + 1))) * 1e9 / (6. * ns), ns)
        };
        let (v, t) = pair(0);
        let (prev, u) = pair(2);
        let mean = (t * v + u * prev) / (t + u);
        let trend = (v - prev) / mean;
        // Estimate the speed at the latest edge under a smooth acceleration.
        // Keep the four-sector mean if the change is within the jitter allowance.
        let rpm = if trend.abs() < 0.02 {
            mean
        } else {
            v + (v - prev) * t / (t + u)
        };
        let mut bias = 0.;
        for k in 0..=2 {
            bias += color(ix(k)) * (self.dt[k] as f64 * 6e-9 * pair(k).0 - width(ix(k))) / 3.;
        }
        let polarity_ok = ((b % 2 == 0) == (d > 0)) == white;
        let usable = polarity_ok && lo <= ACCEPT && hi >= -ACCEPT && (4.0..=70.).contains(&rpm);
        Some(Fit {
            boundary: b,
            step: d,
            span,
            rpm,
            bias: bias.clamp(-ACCEPT, ACCEPT),
            trend,
            usable,
            polarity_ok,
        })
    }

    fn acquire(&mut self, e: Edge) -> Sample {
        let mut count = 0;
        let mut candidate = None;
        let mut sign = 0;
        let mut conflict = false;
        let mut polarity_ok = false;
        // Also consider inverted contrast and larger bias as vetoes. At most
        // eight intervals are retained, with no assumption of initial phase.
        for d in [-1, 1] {
            for b in 0..N {
                if let Some(m) = self.fit(b, d, self.n, e.white) {
                    if count > 0 && sign != d {
                        conflict = true
                    }
                    sign = d;
                    count += 1;
                    polarity_ok |= m.polarity_ok;
                    if m.usable {
                        candidate = Some(m)
                    }
                }
            }
        }
        if count == 0 {
            return self.anchor(e, Some(Issue::Pattern));
        }
        if !polarity_ok {
            return self.anchor(e, Some(Issue::Polarity));
        }
        let Some(m) = candidate else {
            return self.anchor(e, Some(Issue::Distortion));
        };
        if self.n == HISTORY && count != 1 {
            return self.anchor(e, Some(Issue::Ambiguous));
        }
        self.guess = (!conflict).then_some(sign);
        // A changing speed can mimic a new phase just as the first window
        // completes. Require a following edge if the pair speeds disagree.
        let corroborated = self.n > 5 || m.trend.abs() < 0.02;
        if self.n >= 5 && count == 1 && corroborated {
            self.travel = (sign * self.side.forward()) as f64 * m.span;
            self.locked = Some(m);
        } else if count != 1 {
            self.issue = Some(Issue::Ambiguous)
        }
        self.report(e.ns)
    }
    fn clock_error(&mut self) -> Sample {
        self.invalidate(self.watermark);
        self.issue = Some(Issue::Clock);
        self.report(self.watermark)
    }
    pub fn edge(&mut self, ns: u64, seq: u32, white: bool) -> Sample {
        if self.held {
            self.watermark = self.watermark.max(ns);
            return self.report(self.watermark);
        }
        if self.cutoff.is_some_and(|cutoff| ns <= cutoff) {
            return self.report(self.watermark);
        }
        if ns < self.watermark {
            return self.clock_error();
        }
        self.watermark = ns;
        let e = Edge { ns, seq, white };
        let Some(last) = self.last else {
            return self.anchor(e, None);
        };
        let dt = ns - last.ns;
        if seq != last.seq.wrapping_add(1) {
            return self.anchor(e, Some(Issue::Sequence));
        }
        if last.white == white {
            return self.anchor(e, Some(Issue::Level));
        }
        if dt < 7_000_000 {
            return self.anchor(e, Some(Issue::Chatter));
        }
        if dt >= self.timeout() {
            return self.anchor(e, Some(Issue::Overdue));
        }
        self.last = Some(e);
        self.issue = None;
        self.dt.rotate_right(1);
        self.dt[0] = dt;
        self.n = (self.n + 1).min(HISTORY);
        if self.n < 4 {
            return self.report(ns);
        }
        let Some(prev) = self.locked else {
            return self.acquire(e);
        };
        let tolerance = 0.08 + prev.trend.abs().min(0.10);
        if (dt as f64 / prev.next_time() - 1.).abs() > tolerance {
            return self.anchor(e, Some(Issue::Prediction));
        }
        let next = (prev.boundary + prev.step).rem_euclid(N);
        let Some(m) = self.fit(next, prev.step, 5, white).filter(|f| f.usable) else {
            return self.anchor(e, Some(Issue::Pattern));
        };
        self.travel += (prev.step * self.side.forward()) as f64 * width(prev.next());
        self.locked = Some(m);
        self.report(ns)
    }
    /// Drain events in timestamp order before polling on the same monotonic clock.
    pub fn sample(&mut self, now: u64) -> Sample {
        if !self.held && now < self.watermark {
            return self.clock_error();
        }
        self.watermark = self.watermark.max(now);
        self.report(self.watermark)
    }
    fn report(&self, now: u64) -> Sample {
        let mut s = Sample {
            state: State::Unknown,
            issue: self.issue,
            forward: None,
            direction_hint: None,
            rpm: None,
            angle_deg: None,
            projected_deg: None,
            travel_deg: None,
            start_ns: None,
            last_ns: self.last.map(|e| e.ns),
        };
        if self.held {
            s.state = State::Held;
            return s;
        }
        if self.issue.is_some() && self.n == 0 {
            s.state = State::Discontinuity;
        }
        let Some(e) = self.last else { return s };
        let elapsed = now - e.ns;
        if elapsed >= self.timeout() {
            s.state = State::Quiet;
            s.issue = Some(Issue::Overdue);
            return s;
        }
        if let Some(d) = self.guess {
            let sign = d * self.side.forward();
            s.state = State::Tentative;
            if let Some(m) = self.locked {
                s.state = State::Tracking;
                s.forward = Some(sign > 0);
                s.start_ns = Some(self.start);
                let a = (phase(m.boundary) * self.side.forward() as f64).rem_euclid(360.);
                s.angle_deg = Some(a);
                let fraction = elapsed as f64 / m.next_time();
                if fraction < 1. {
                    s.projected_deg =
                        Some((a + sign as f64 * width(m.next()) * fraction).rem_euclid(360.));
                }
                s.rpm = Some(sign as f64 * m.rpm);
                s.travel_deg = Some(self.travel);
            } else {
                s.direction_hint = Some(sign > 0);
            }
        }
        s
    }
}
#[cfg(test)]
#[path = "trials.rs"]
mod tests;
