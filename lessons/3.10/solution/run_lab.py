"""Driver for AIE 3.10: print the lab's measured serving table (the fmt
line is the frozen numbers validate.py re-derives)."""
import serving_lab as lab


def fmt(m):
    a = m["static-contiguous"]
    b = m["static-paged"]
    c = m["continuous-contiguous"]
    d = m["continuous-paged"]
    s = m["sweep_best"]
    return "{} {} {} {} {} {} {} {} {} {} {} {} {} {} {}".format(
        a["makespan_steps"], b["makespan_steps"], c["makespan_steps"], d["makespan_steps"],
        int(round(a["throughput_tok_per_step"] * 100)), int(round(d["throughput_tok_per_step"] * 100)),
        a["p95_latency_steps"], d["p95_latency_steps"],
        int(round(a["reservation_waste"] * 10000)), int(round(d["reservation_waste"] * 10000)),
        c["frag_events"], a["idle_slot_steps"], d["idle_slot_steps"],
        s["max_seqs"], s["block"])


def main():
    m = lab.measure()
    for mode in ("static-contiguous", "static-paged", "continuous-contiguous", "continuous-paged"):
        r = m[mode]
        print("{:22s} makespan {} steps  thr {:.2f} tok/step  mean {:.1f}  p95 {} steps  res-waste {:.2%}  idle {}  frag {}".format(
            mode, r["makespan_steps"], r["throughput_tok_per_step"], r["mean_latency_steps"],
            r["p95_latency_steps"], r["reservation_waste"], r["idle_slot_steps"], r["frag_events"]))
    print("sweep rows (max_seqs, block, p95, throughput, waste):")
    for r in m["sweep_rows"]:
        print("  {} {} {} {:.2f} {:.4f}".format(r["max_seqs"], r["block"], r["p95"], r["throughput"], r["waste"]))
    print("sweep_best", m["sweep_best"])
    print(fmt(m))


if __name__ == "__main__":
    main()
