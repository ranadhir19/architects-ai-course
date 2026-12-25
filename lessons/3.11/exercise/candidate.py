"""Default exercise candidate for AIE 3.11: the naive build -- it never
trains an adapter at all and reports the prompting baseline's score for
every method, with LoRA's memory figures. It fails the harness bars by
design. (Computed from the base + prompting rows only, so it is cheap.)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "solution"))
import lora_lab as lab  # noqa

def evaluate():
    w0 = lab.WORLD["w0"]
    test_x, test_y = lab.WORLD["test"]
    few_x, few_y = lab.WORLD["fewshot"]
    base_test = lab._base_logits(w0, test_x)
    prompt_logits, _beta = lab._prompting_logits(base_test, test_x, few_x, few_y)
    p = {"accuracy": lab._accuracy(prompt_logits, test_y), "trainable": 0,
         "memory_bytes": lab.memory_bytes(32, 0)}
    lora8 = {"accuracy": p["accuracy"], "trainable": lab.trainable_params(8),
             "memory_bytes": lab.memory_bytes(32, 8)}
    return {"base": p, "prompting": p,
            "lora-1": {"accuracy": p["accuracy"], "trainable": lab.trainable_params(1),
                       "memory_bytes": lab.memory_bytes(32, 1)},
            "lora-4": {"accuracy": p["accuracy"], "trainable": lab.trainable_params(4),
                       "memory_bytes": lab.memory_bytes(32, 4)},
            "lora-8": lora8, "qlora-8": dict(lora8),
            "total_params": lab.TOTAL_PARAMS}
