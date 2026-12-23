"""Driver for AIE 3.09: print the lab's measured precision table (fmt line is
the frozen numbers validate.py re-derives)."""
import quant_lab as lab

def fmt(m):
    f, a, b, g = m["fp32"], m["int8-row"], m["int4-row"], m["int4-global"]
    return "{} {} {} {} {} {} {} {} {} {} {} {}".format(
        f["correct"], a["correct"], b["correct"], g["correct"], g["flips"],
        f["memory_bytes"], a["memory_bytes"], b["memory_bytes"], g["memory_bytes"],
        int(round(a["mae"] * 10000)), int(round(b["mae"] * 10000)), int(round(g["mae"] * 10000)))

def main():
    m = lab.measure()
    for mode in ("fp32", "int8-row", "int4-row", "int4-global"):
        r = m[mode]
        print("{:12s} correct {}/{}  acc {:.4f}  flips {}  mae {:.4f}  max {:.4f}  mem {} B  speed {:.2f}x".format(
            mode, r["correct"], r["n"], r["accuracy"], r["flips"], r["mae"], r["max_err"], r["memory_bytes"], r["speed_x"]))
    print(fmt(m))

if __name__ == "__main__":
    main()
