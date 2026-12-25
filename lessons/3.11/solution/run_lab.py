"""Driver for AIE 3.11: print the lab's measured adaptation table (the fmt
line is the frozen numbers validate.py re-derives)."""
import lora_lab as lab


def fmt(m):
    keys = ("base", "prompting", "lora-1", "lora-2", "lora-4", "lora-8",
            "quantised-base", "qlora-8", "ceiling")
    accs = [int(round(m[k]["accuracy"] * 10000)) for k in keys]
    return "{} {} {} {} {} {} {} {} {} {} {} {} {} {} {}".format(
        *accs,
        m["lora-8"]["trainable"], m["total_params"],
        m["lora-8"]["memory_bytes"], m["qlora-8"]["memory_bytes"],
        int(round(m["base"]["probe_accuracy"] * 10000)),
        int(round(m["lora-8"]["probe_accuracy"] * 10000)))


def main():
    m = lab.measure()
    for k in ("base", "prompting", "lora-1", "lora-2", "lora-4", "lora-8",
              "quantised-base", "qlora-8", "ceiling"):
        r = m[k]
        print("{:16s} acc {:.4f}  trainable {}  memory {} B".format(
            k, r["accuracy"], r["trainable"], r["memory_bytes"]))
    print("prompting beta", m["prompting"]["beta"])
    print("probe: base {:.4f}  lora-8 {:.4f}".format(
        m["base"]["probe_accuracy"], m["lora-8"]["probe_accuracy"]))
    print("total base params", m["total_params"], " true update rank", m["true_rank"])
    print(fmt(m))


if __name__ == "__main__":
    main()
