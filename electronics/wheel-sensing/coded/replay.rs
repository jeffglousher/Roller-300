//! Offline replay from stdin. No access to GPIO, actuators or platform services.
mod reader;
use reader::{Issue, Reader, Sample, Side, State};

#[derive(Default)]
struct Bench {
    count: usize,
    locked: Option<usize>,
    last: Option<(u64, u32, bool)>,
    first: u64,
    rpm_min: f64,
    rpm_max: f64,
    travel: f64,
    shortest: u64,
    longest: u64,
    error: Option<String>,
}
impl Bench {
    fn observe(&mut self, row: usize, ns: u64, seq: u32, white: bool, s: Sample, mode: &str) {
        if self.error.is_some() {
            return;
        }
        if let Some((prev, id, level)) = self.last {
            if seq != id.wrapping_add(1) || ns <= prev || level == white {
                self.error=Some(format!("Row {row} breaks timestamp, sequence or color order. Check lost or duplicate events."));
                return;
            }
            self.shortest = self.shortest.min(ns - prev);
            self.longest = self.longest.max(ns - prev);
        } else {
            self.first = ns;
            self.shortest = u64::MAX;
            self.rpm_min = f64::INFINITY;
            if mode == "coupon" && !white {
                self.error = Some("Start over a dark lead-in and check the input polarity.".into());
                return;
            }
        }
        self.last = Some((ns, seq, white));
        self.count += 1;
        if mode == "coupon" {
            return;
        }
        if s.state == State::Discontinuity || (self.locked.is_some() && s.state != State::Tracking)
        {
            let why=match s.issue {
                Some(Issue::Polarity)=>"Check black and white polarity, the reader and print colors.",
                Some(Issue::Distortion)=>"Check mark widths, optical contrast and rotation rate.",
                Some(Issue::Chatter)=>"Check sensor chatter and timestamp units.",
                Some(Issue::Overdue)=>"Check for a missing edge or a pause.",
                _=>"Use the coded wheel and a smooth steady rotation. Check clearance and signal quality."
            };
            self.error = Some(format!(
                "Row {row} lost the sequence ({:?}). {why}",
                s.issue.unwrap_or(Issue::Pattern)
            ));
            return;
        }
        if let Some(v) = s.rpm {
            if (mode == "forward") != (v > 0.) {
                self.error=Some(format!("Row {row} has the opposite direction. Check side assignment, physical direction and polarity."));
                return;
            }
            self.locked.get_or_insert(self.count - 1);
            self.rpm_min = self.rpm_min.min(v.abs());
            self.rpm_max = self.rpm_max.max(v.abs());
            self.travel = s.travel_deg.unwrap().abs();
        }
    }
    fn summary(&self, side: &str, mode: &str) -> Result<String, String> {
        if let Some(msg) = &self.error {
            return Err(msg.clone());
        }
        if mode == "coupon" {
            if self.count != 8 {
                return Err(format!("Expected four white pulses (8 edges), got {} edges on {side}. Check the lead-in, gap and contrast.",self.count));
            }
            return Ok(format!("{side} coupon | 4 white pulses, 8 edges. Count and order only. Speed and widths unverified."));
        }
        if self.count < 49 || self.travel < 360. || self.locked.is_none() {
            return Err(format!(
                "{side} has {} edges. Capture at least 49 consecutive edges including a full turn.",
                self.count
            ));
        }
        let mean = self.travel * 1e9 / (6. * (self.last.unwrap().0 - self.first) as f64);
        Ok(format!("{side} {mode} | {} edges, {:.2} turns, lock after {} intervals, {:.2} rpm mean ({:.2} to {:.2}), intervals {:.2} to {:.2} ms. Offline signal check only.",
            self.count,self.travel/360.,self.locked.unwrap(),mean,self.rpm_min,self.rpm_max,self.shortest as f64/1e6,self.longest as f64/1e6))
    }
}

use std::io::{self, BufRead, Write};
fn number(x: Option<f64>) -> String {
    x.map(|v| format!("{v:.3}")).unwrap_or_default()
}
fn run() -> Result<(), Box<dyn std::error::Error>> {
    let mut left = Reader::new(Side::Left);
    let mut right = Reader::new(Side::Right);
    let mut out = io::BufWriter::new(io::stdout().lock());
    let args: Vec<_> = std::env::args().skip(1).collect();
    let check = match args.as_slice() {
        [] => None,
        [flag, side] if flag == "--trace" && matches!(side.as_str(), "L" | "R") => None,
        [flag, side, mode]
            if flag == "--check"
                && matches!(side.as_str(), "L" | "R")
                && matches!(mode.as_str(), "coupon" | "forward" | "reverse") =>
        {
            Some((side.as_str(), mode.as_str()))
        }
        _ => return Err(
            "Expected stdin CSV with optional --trace L|R or --check L|R forward|reverse|coupon"
                .into(),
        ),
    };
    let mut bench = Bench::default();
    if check.is_none() {
        writeln!(
            out,
            "ns,side,state,direction,rpm,angle_deg,travel_deg,start_ns,last_ns,projected_deg,issue,direction_hint"
        )?;
    }
    for (idx, line) in io::stdin().lock().lines().enumerate() {
        let raw = line?;
        let line = raw.trim_start_matches('\u{feff}');
        if idx == 0 && line == "ns,side,event,seq" {
            continue;
        }
        let fields: Vec<_> = line.split(',').map(str::trim).collect();
        let [time, side, event, seq] = fields.as_slice() else {
            return Err(format!("row {} requires ns,side,event,seq", idx + 1).into());
        };
        let now = time.parse::<u64>().map_err(|_| {
            format!(
                "Row {} needs an unsigned timestamp in nanoseconds.",
                idx + 1
            )
        })?;
        if args.len() == 2 && args[1] != *side {
            continue;
        }
        let r = match *side {
            "L" => &mut left,
            "R" => &mut right,
            _ => return Err("expected L or R".into()),
        };
        let sample = match *event {
            "hold" if seq.is_empty() => {
                r.hold(now);
                r.sample(now)
            }
            "white" | "black" => r.edge(
                now,
                seq.parse::<u32>().map_err(|_| {
                    format!(
                        "Row {} needs an unsigned per-line sequence number.",
                        idx + 1
                    )
                })?,
                *event == "white",
            ),
            "reset" if seq.is_empty() => {
                r.invalidate(now);
                r.sample(now)
            }
            "poll" if seq.is_empty() => r.sample(now),
            _ => return Err(format!("bad event or sequence on row {}", idx + 1).into()),
        };
        if let Some((wanted, mode)) = check {
            if *side == wanted {
                if !matches!(*event, "white" | "black") {
                    return Err(
                        "Bench mode expects one continuous sweep with edge rows only.".into(),
                    );
                }
                bench.observe(
                    idx + 1,
                    now,
                    seq.parse::<u32>()?,
                    *event == "white",
                    sample,
                    mode,
                )
            }
            continue;
        }
        let name = |v| match v {
            Some(true) => "forward",
            Some(false) => "reverse",
            None => "",
        };
        writeln!(
            out,
            "{now},{side},{:?},{},{},{},{},{},{},{},{},{}",
            sample.state,
            name(sample.forward),
            number(sample.rpm),
            number(sample.angle_deg),
            number(sample.travel_deg),
            sample.start_ns.map(|t| t.to_string()).unwrap_or_default(),
            sample.last_ns.map(|t| t.to_string()).unwrap_or_default(),
            number(sample.projected_deg),
            sample.issue.map(|x| format!("{x:?}")).unwrap_or_default(),
            name(sample.direction_hint)
        )?;
    }
    if let Some((side, mode)) = check {
        writeln!(out, "{}", bench.summary(side, mode)?)?;
    }
    out.flush()?;
    Ok(())
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    run()
}
