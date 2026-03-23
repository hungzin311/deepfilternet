from fastapi.responses import JSONResponse
import numpy as np
import torch
import io
from scipy.io.wavfile import write

def tensor_to_json_response(x):
    """
    Convert torch.tensor or numpy.array into a structured JSONResponse.
    """
    if isinstance(x, torch.Tensor):
        data = x.detach().cpu().tolist()
        return {
            "framework": "torch",
            "dtype": str(x.dtype).replace("torch.", ""),
            "shape": list(x.shape),
            "data": data
        }

    elif isinstance(x, np.ndarray):
        data = x.tolist()
        return {
            "framework": "numpy",
            "dtype": str(x.dtype),
            "shape": list(x.shape),
            "data": data
        }

    else:
        raise ValueError("Input must be torch.Tensor or numpy.ndarray")

def json_to_tensor(json_dict):
    """
    Convert JSONResponse dict back to torch.tensor or numpy.array.
    """
    framework = json_dict["framework"]
    dtype = json_dict["dtype"]
    shape = tuple(json_dict["shape"])
    data = json_dict["data"]

    if framework == "torch":
        return torch.tensor(data, dtype=getattr(torch, dtype)).reshape(shape)

    elif framework == "numpy":
        return np.array(data, dtype=dtype).reshape(shape)

    else:
        raise ValueError("Unknown framework in JSON")

def tensor_to_audio_bytes(tensor: torch.Tensor, sample_rate: int = 16000):
    """
    Convert torch.tensor audio -> WAV bytes for io.BytesIO
    """
    # 1. Convert to numpy
    audio_np = tensor.detach().cpu().numpy()

    # 2. Scale to int16 (WAV PCM)
    if audio_np.dtype != np.int16:
        audio_np = (audio_np * 32767).astype(np.int16)

    # 3. Write WAV into memory buffer
    buffer = io.BytesIO()
    write(buffer, sample_rate, audio_np)   # writes WAV header + PCM data
    buffer.seek(0)

    return buffer.getvalue()