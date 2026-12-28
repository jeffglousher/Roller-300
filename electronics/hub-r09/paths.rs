// R09 local routing aid. Grid is 0.1 mm. Input is read back from KiCad, including immutable USB geometry.
use std::{
    cmp::Reverse,
    collections::BinaryHeap,
    env, fs,
    io::{BufWriter, Write},
};
const W: usize = 861;
const L: usize = W * 951;
#[derive(Clone)]
struct Item {
    k: char,
    n: String,
    pin: String,
    x: f64,
    y: f64,
    u: f64,
    v: f64,
    r: f64,
    l: usize,
}
fn id(x: f64, y: f64) -> usize {
    (x * 10.).round() as usize + (y * 10.).round() as usize * W
}
fn xy(i: usize) -> (f64, f64) {
    ((i % W) as f64 / 10., (i % L / W) as f64 / 10.)
}
impl Item {
    fn pos(&self) -> usize {
        id(self.x, self.y)
    }
    fn mark(&self, n: &str, rad: f64, mask: &mut [u8]) {
        let same = self.n == n;
        let rect = self.k == 'P' || self.k == 'R' || self.k == 'Z';
        let (x, y, u, v) = (self.x, self.y, self.u, self.v);
        let (dx, dy) = (u - x, v - y);
        let inv = 1. / (dx * dx + dy * dy).max(1e-10);
        let (x0, x1, y0, y1) = if rect {
            (x - u / 2., x + u / 2., y - v / 2., y + v / 2.)
        } else {
            (x.min(u), x.max(u), y.min(v), y.max(v))
        };
        let edge = matches!(self.k, 'H' | 'R');
        let space = if edge { 0.53 } else { 0.178 };
        let limit = self.r + space + rad;
        let vr = if self.k == 'Z' {
            0.40
        } else if edge {
            self.r + 0.84
        } else if self.k == 'V' {
            0.76
        } else if self.k == 'T' && same {
            0.
        } else if same {
            0.35
        } else {
            self.r + 0.47
        };
        let m = limit.max(vr);
        let (lo, hi) = (
            ((x0 - m) * 10.).floor() as usize,
            (((x1 + m) * 10.).ceil() as usize).min(W - 1),
        );
        for j in ((y0 - m) * 10.).floor() as usize..=(((y1 + m) * 10.).ceil() as usize).min(950) {
            let b = j as f64 / 10.;
            for i in lo..=hi {
                let a = i as f64 / 10.;
                let d = if rect {
                    (a - x).abs().sub(u / 2.).max(0.).powi(2)
                        + (b - y).abs().sub(v / 2.).max(0.).powi(2)
                } else {
                    let t = (((a - x) * dx + (b - y) * dy) * inv).clamp(0., 1.);
                    (a - x - t * dx).powi(2) + (b - y - t * dy).powi(2)
                };
                if d < vr * vr {
                    mask[j * W + i] |= 4
                }
                if self.k != 'Z' && !same && d < limit * limit {
                    mask[j * W + i] |= self.l as u8
                }
            }
        }
    }
}
use std::ops::Sub;
fn path(items: &[Item], n: &str, w: f64, a: usize, goal: Option<usize>) -> Vec<usize> {
    let mut mask = vec![0u8; L];
    for o in items {
        o.mark(n, w / 2., &mut mask)
    }
    // Both faces of the plated GPIO header are valid starting / ending nodes.
    let through = |k: usize| {
        items
            .iter()
            .any(|o| o.l == 3 && o.k == 'P' && o.n == n && o.pos() == k)
    };
    let start = a;
    let both = goal.is_some_and(through);
    let h = |i: usize| -> i32 {
        if let Some(b) = goal {
            let dx = (i % W).abs_diff(b % W);
            let dy = (i % L / W).abs_diff(b / W);
            (dx.max(dy) * 10 + dx.min(dy) * 4) as i32
        } else {
            0
        }
    };
    let mut q = BinaryHeap::new();
    let mut dist = vec![i32::MAX; 2 * L];
    let mut prev = vec![usize::MAX; 2 * L];
    dist[start] = 0;
    prev[start] = start;
    q.push(Reverse((h(start), 0, start)));
    if through(start) {
        dist[start + L] = 0;
        prev[start + L] = start + L;
        q.push(Reverse((h(start), 0, start + L)));
    }
    while let Some(Reverse((_, g, i))) = q.pop() {
        if dist[i] < g {
            continue;
        }
        let j = i % L;
        if goal.map_or(mask[j] & 4 == 0, |end| i == end || (both && i == end + L)) {
            let mut chain = vec![i];
            let mut k = i;
            while prev[k] != k {
                assert!(chain.len() < 2 * L && dist[prev[k]] < dist[k]);
                k = prev[k];
                chain.push(k);
            }
            chain.reverse();
            return chain
                .iter()
                .enumerate()
                .filter_map(|(j, &p)| {
                    if j == 0 || j + 1 == chain.len() || chain[j + 1] + chain[j - 1] != 2 * p {
                        Some(p)
                    } else {
                        None
                    }
                })
                .collect();
        }
        let x = j % W;
        let y = j / W;
        for (d, f) in [
            (1, 10),
            (-1, 10),
            (861, 10),
            (-861, 10),
            (860, 14),
            (-860, 14),
            (862, 14),
            (-862, 14),
            (if i < L { L as i32 } else { -(L as i32) }, 760),
        ] {
            let k = (i as i32 + d) as usize;
            if f == 760 {
                if goal.is_none() || mask[j] & 4 != 0 || x < 10 || y < 10 || x > 850 || y > 940 {
                    continue;
                }
            } else if mask[k % L] & (1 << (i / L)) != 0
                || k % W < 8
                || k % W > 852
                || k % L / W < 8
                || k % L / W > 942
            {
                continue;
            }
            let ng = g
                + f
                + if i % L != start && i as i32 - prev[i] as i32 != d {
                    23
                } else {
                    0
                };
            if ng < dist[k] {
                dist[k] = ng;
                prev[k] = i;
                q.push(Reverse((ng + h(k), ng, k)))
            }
        }
    }
    vec![]
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let mut objs = Vec::<Item>::new();
    let mut file = BufWriter::new(fs::File::create(&args[2]).unwrap());
    for line in fs::read_to_string(&args[1]).unwrap().lines() {
        let s: Vec<_> = line.split_whitespace().collect();
        let f = |i: usize| s[i].parse::<f64>().unwrap();
        let mut o = Item {
            k: line.chars().next().unwrap(),
            n: s[1].into(),
            pin: String::new(),
            x: 0.,
            y: 0.,
            u: 0.,
            v: 0.,
            r: 0.,
            l: 3,
        };
        match o.k {
            'P' => {
                o.pin = s[2].into();
                o.x = f(3);
                o.y = f(4);
                o.u = f(5);
                o.v = f(6);
                o.l = if s[7] == "1" { 3 } else { 1 };
            }
            'T' => {
                o.x = f(2);
                o.y = f(3);
                o.u = f(4);
                o.v = f(5);
                o.r = f(6) / 2.;
                o.l = 1 << s[7].parse::<usize>().unwrap();
            }
            'V' => {
                o.x = f(2);
                o.y = f(3);
                o.u = o.x;
                o.v = o.y;
                o.r = f(4) / 2.;
            }
            'H' => {
                o.x = f(1);
                o.y = f(2);
                o.u = o.x;
                o.v = o.y;
                o.r = f(3);
            }
            _ => panic!(),
        }
        objs.push(o)
    }
    for (x, y, u, v) in [
        (3.5, 25.5, 7., 7.),
        (21., 64., 2.1, 2.3),
        (65., 64., 2.1, 2.3),
        (21., 84., 2.1, 2.3),
        (65., 84., 2.1, 2.3),
        (72.575, 20.8, 4.55, 4.4),
    ] {
        objs.push(Item {
            k: if x == 72.575 { 'Z' } else { 'R' },
            n: "_".into(),
            pin: String::new(),
            x,
            y,
            u,
            v,
            r: 0.,
            l: 3,
        });
    }
    let mut jobs = Vec::new();
    for line in fs::read_to_string(&args[3]).unwrap().lines() {
        let mut s = line.split_whitespace();
        let n = s.next().unwrap();
        let w: f64 = s.next().unwrap().parse().unwrap();
        let pins: Vec<usize> = s
            .map(|v| {
                objs.iter()
                    .find(|o| o.pin == v && o.n == n)
                    .unwrap_or_else(|| panic!("{v} {n}"))
                    .pos()
            })
            .collect();
        jobs.push((n.to_string(), w, pins))
    }
    let mut failures = 0;
    for (n, w, pins) in jobs {
        let mut tree = vec![];
        for &a in &pins {
            let goal = tree.iter().copied().min_by_key(|&v: &usize| {
                (v % W).abs_diff(a % W).pow(2) + (v / W).abs_diff(a / W).pow(2)
            });
            if goal.is_none() && n != "GND" && n != "SYS_5V" {
                tree.push(a);
                continue;
            }
            let mut usew = w;
            let mut line = path(&objs, &n, w, a, goal);
            if line.is_empty() && w > 0.18 {
                usew = 0.18;
                line = path(&objs, &n, usew, a, goal);
                eprintln!("neck {n} {:?}", xy(a))
            }
            if line.is_empty() {
                failures += 1;
                eprintln!("unrouted {n} {:?} -> {:?}", xy(a), goal.map(xy));
                continue;
            }
            if goal.is_none() {
                line.push(line.last().unwrap() + L)
            }
            for pair in line.windows(2) {
                let (s, t) = (pair[0], pair[1]);
                let (x, y) = xy(s);
                let (u, v) = xy(t);
                let via = s / L != t / L;
                if via {
                    writeln!(file, "V {n} {x} {y}").unwrap()
                } else {
                    writeln!(file, "T {n} {} {usew} {x},{y} {u},{v}", s / L).unwrap()
                }
                objs.push(Item {
                    k: if via { 'V' } else { 'T' },
                    n: n.clone(),
                    pin: String::new(),
                    x,
                    y,
                    u,
                    v,
                    r: if via { 0.275 } else { usew / 2. },
                    l: if via { 3 } else { 1 << (s / L) },
                })
            }
            if goal.is_some() {
                tree.push(a)
            }
        }
    }
    println!("Finished with {failures} missing paths");
}
