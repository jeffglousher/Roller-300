//! Offline replay from stdin. No access to GPIO, actuators or platform services.
mod reader;
use reader::{Reader, Side};
use std::io::{self, BufRead, Write};
fn number(x: Option<f64>) -> String {
    x.map(|v| format!("{v:.3}")).unwrap_or_default()
}
fn run() -> Result<(), Box<dyn std::error::Error>> {
    let mut left = Reader::new(Side::Left);
    let mut right = Reader::new(Side::Right);
    let mut out = io::BufWriter::new(io::stdout().lock());
    writeln!(
        out,
        "ns,side,state,direction,rpm,angle_deg,travel_deg,start_ns,last_ns"
    )?;
    for (idx, line) in io::stdin().lock().lines().enumerate() {
        let line = line?;
        if idx == 0 && line == "ns,side,event,seq" {
            continue;
        }
        let fields: Vec<_> = line.split(',').map(str::trim).collect();
        let [time, side, event, seq] = fields.as_slice() else {
            return Err(format!("row {} requires ns,side,event,seq", idx + 1).into());
        };
        let now = time.parse::<u64>()?;
        let r = match *side {
            "L" => &mut left,
            "R" => &mut right,
            _ => return Err("expected L or R".into()),
        };
        let sample = match *event {
            "white" | "black" => r.edge(now, seq.parse::<u32>()?, *event == "white"),
            "reset" if seq.is_empty() => {
                r.invalidate(now);
                r.sample(now)
            }
            "poll" if seq.is_empty() => r.sample(now),
            _ => return Err(format!("bad event or sequence on row {}", idx + 1).into()),
        };
        let dir = match sample.forward {
            Some(true) => "forward",
            Some(false) => "reverse",
            None => "",
        };
        writeln!(
            out,
            "{now},{side},{:?},{dir},{},{},{},{},{}",
            sample.state,
            number(sample.rpm),
            number(sample.angle_deg),
            number(sample.travel_deg),
            sample.start_ns.map(|t| t.to_string()).unwrap_or_default(),
            sample.last_ns.map(|t| t.to_string()).unwrap_or_default()
        )?;
    }
    out.flush()?;
    Ok(())
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    run()
}
