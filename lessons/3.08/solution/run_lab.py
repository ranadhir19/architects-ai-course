"""Driver for AIE 3.08: print the lab's measured policy table (fmt lines are
the frozen numbers validate.py re-derives)."""
import routing_lab as lab

def fmt(m):
    f = m["router+cache-guarded"]; t = m["traps-naive"]; g = m["traps-guarded"]
    line1 = "{} {} {} {} {} {} {} {} {} {}".format(
        f["n"], m["always-small"]["correct"], m["always-large"]["correct"],
        m["router"]["correct"], f["correct"], f["hits"],
        int(round(m["always-small"]["cost"] * 1000)), int(round(m["always-large"]["cost"] * 1000)),
        int(round(m["router"]["cost"] * 1000)), int(round(f["cost"] * 1000)))
    line2 = "{} {} {} {} {} {}".format(t["correct"], t["hits"], g["correct"], g["hits"],
        m["router"]["prefix_tokens_no_kv"], m["router"]["prefix_tokens_with_kv"])
    return line1 + "\n" + line2

def main():
    m = lab.measure()
    for mode in ("always-small", "always-large", "router", "router+cache-naive", "router+cache-guarded"):
        r = m[mode]
        print("{:22s} correct {}/{}  acc {:.4f}  cost ${:.4f}  hits {}  calls {}".format(
            mode, r["correct"], r["n"], r["accuracy"], r["cost"], r["hits"], r["calls"]))
    for mode in ("traps-naive", "traps-guarded", "traps-nocache"):
        r = m[mode]
        print("{:22s} correct {}/{}  acc {:.4f}  cost ${:.4f}  hits {}".format(
            mode, r["correct"], r["n"], r["accuracy"], r["cost"], r["hits"]))
    r = m["router"]
    print("prefix tokens per full run: {} without KV reuse, {} with KV reuse ({} calls)".format(
        r["prefix_tokens_no_kv"], r["prefix_tokens_with_kv"], r["calls"]))
    print(fmt(m))

if __name__ == "__main__":
    main()
