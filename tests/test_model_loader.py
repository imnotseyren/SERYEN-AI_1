"""Isolated tests for model loading without downloading real weights."""
import importlib
import sys
import types
from contextlib import nullcontext
from types import SimpleNamespace


def load_loader_with_fakes(
    monkeypatch, *, cuda_available=False, fail_first_load=False,
    fail_first_device_move=False,
):
    calls = {"threads": [], "tokenizer": [], "model": [], "device": []}

    class FakeModel:
        def to(self, device):
            calls["device"].append(device)
            if fail_first_device_move and len(calls["device"]) == 1:
                raise RuntimeError("simulated CUDA allocation failure during .to()")
            return self

        def eval(self):
            calls["eval"] = True
            return self

    class FakeTokenizer:
        pass

    class FakeAutoTokenizer:
        @staticmethod
        def from_pretrained(*args, **kwargs):
            calls["tokenizer"].append((args, kwargs))
            return FakeTokenizer()

    class FakeAutoModel:
        @staticmethod
        def from_pretrained(*args, **kwargs):
            calls["model"].append((args, kwargs))
            if fail_first_load and len(calls["model"]) == 1:
                raise RuntimeError("simulated CUDA allocation failure")
            return FakeModel()

    fake_torch = types.ModuleType("torch")
    fake_torch.cuda = SimpleNamespace(
        is_available=lambda: cuda_available, empty_cache=lambda: None
    )
    fake_torch.set_num_threads = lambda count: calls["threads"].append(count)
    fake_torch.float32 = "float32"
    fake_torch.inference_mode = nullcontext

    fake_transformers = types.ModuleType("transformers")
    fake_transformers.AutoTokenizer = FakeAutoTokenizer
    fake_transformers.AutoModelForCausalLM = FakeAutoModel

    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "transformers", fake_transformers)
    sys.modules.pop("models.model_loader", None)
    loader = importlib.import_module("models.model_loader")
    return loader, calls


def test_load_model_uses_cpu_and_caches_loaded_model(monkeypatch):
    loader, calls = load_loader_with_fakes(monkeypatch)

    first = loader.load_model()
    second = loader.load_model()

    assert first == second
    assert first[2] == "cpu"
    assert calls["threads"] == [1]
    assert len(calls["tokenizer"]) == 1
    assert len(calls["model"]) == 1
    assert calls["device"] == ["cpu"]
    assert calls["eval"] is True


def test_load_model_retries_on_cpu_after_cuda_load_error(monkeypatch):
    loader, calls = load_loader_with_fakes(
        monkeypatch, cuda_available=True, fail_first_load=True
    )

    tokenizer, model, device = loader.load_model()

    assert tokenizer is not None
    assert model is not None
    assert device == "cpu"
    assert len(calls["model"]) == 2
    assert calls["model"][0][1]["torch_dtype"] == "auto"
    assert calls["model"][1][1]["torch_dtype"] == "float32"
    assert calls["device"] == ["cpu"]


def test_load_model_retries_on_cpu_after_cuda_device_move_error(monkeypatch):
    loader, calls = load_loader_with_fakes(
        monkeypatch, cuda_available=True, fail_first_device_move=True
    )

    tokenizer, model, device = loader.load_model()

    assert tokenizer is not None
    assert model is not None
    assert device == "cpu"
    assert len(calls["model"]) == 2
    assert calls["device"] == ["cuda", "cpu"]
    assert calls["model"][1][1]["torch_dtype"] == "float32"
