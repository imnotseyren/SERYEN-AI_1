"""Lazy Transformers model loader with CPU fallback."""
from threading import Lock

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from models.model_config import MODEL_NAME

_tokenizer = None
_model = None
_device = None
_load_lock = Lock()
_generation_lock = Lock()


def load_model():
    global _tokenizer, _model, _device
    if _model is not None:
        return _tokenizer, _model, _device

    with _load_lock:
        if _model is not None:
            return _tokenizer, _model, _device

        # The default keeps CPU inference predictable on small machines.
        torch.set_num_threads(int(__import__("os").getenv("SERYEN_CPU_THREADS", "1")))
        _device = "cuda" if torch.cuda.is_available() else "cpu"
        _tokenizer = AutoTokenizer.from_pretrained(
            MODEL_NAME, trust_remote_code=True
        )
        try:
            _model = AutoModelForCausalLM.from_pretrained(
                MODEL_NAME,
                torch_dtype="auto",
                low_cpu_mem_usage=True,
                trust_remote_code=True,
            )
        except (RuntimeError, MemoryError):
            if _device == "cpu":
                raise
            _device = "cpu"
            _model = AutoModelForCausalLM.from_pretrained(
                MODEL_NAME,
                torch_dtype=torch.float32,
                low_cpu_mem_usage=True,
                trust_remote_code=True,
            )

        _model.to(_device)
        _model.eval()
        return _tokenizer, _model, _device


def generate_reply(messages, generation_config):
    tokenizer, model, device = load_model()
    rendered = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True,
        enable_thinking=False,
    )
    inputs = tokenizer(rendered, return_tensors="pt")
    inputs = {key: value.to(device) for key, value in inputs.items()}

    with _generation_lock, torch.inference_mode():
        output = model.generate(**inputs, **generation_config)
    new_tokens = output[0][inputs["input_ids"].shape[1]:]
    return tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
