"""Driver for AIE 3.12: print the lab's measured preference table (the fmt
line is the frozen numbers validate.py re-derives)."""
import preference_lab as lab


def fmt(m):
    keys = ("base", "rm", "dpo-low", "dpo", "dpo-high", "rlhf-peak",
            "rlhf-late", "mitigated", "ceiling")
    accs = [int(round(m[k]["accuracy"] * 10000)) for k in keys]
    return "{} {} {} {} {} {} {} {} {} {} {} {} {}".format(
        *accs,
        int(round(m["rlhf-peak"]["mean_length"] * 1000)),
        int(round(m["rlhf-late"]["mean_length"] * 1000)),
        int(round(m["mitigated"]["mean_length"] * 1000)),
        int(round(m["rm"]["length_weight"] * 1000)))


def main():
    m = lab.measure()
    for k in ("base", "rm", "dpo-low", "dpo", "dpo-high", "rlhf-peak",
              "rlhf-late", "mitigated", "ceiling"):
        r = m[k]
        extra = ""
        if "mean_length" in r:
            extra = "  step {}  mean_length {:.3f}  proxy {:.3f}".format(
                r.get("step", lab.RLHF_STEPS), r["mean_length"], r["proxy_reward"])
        print("{:12s} acc {:.4f}{}".format(k, r["accuracy"], extra))
    print("rm length weight {:.3f}  rm train acc {:.4f}".format(
        m["rm"]["length_weight"], m["rm"]["train_accuracy"]))
    print("counts", m["counts"])
    print(fmt(m))


if __name__ == "__main__":
    main()
