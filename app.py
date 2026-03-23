from fastapi import FastAPI, File, UploadFile
from fastapi.responses import Response
from pathlib import Path
from df import enhance, init_df
import shutil
import torchaudio
import time
import torch
import io
import os
import soundfile as sf
import resampy

app = FastAPI(title="DeepFilterNet API")

#DENOISE_LEVEL = int(os.environ["denoise_level"]) if "denoise_level" in os.environ else None
DENOISE_LEVEL = None
OUTPUT_DIR = Path("/app/output")
OUTPUT_DIR.mkdir(exist_ok=True)
# Load model 1 lần lúc startup
model, df_state, model_name, df_sr = init_df('DeepFilterNet3')
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device).eval()
@app.post("/denoise")
async def denoise_audio(file: UploadFile = File(...)):
    try:
        audio_bytes = await file.read()
        waveform, sr = torchaudio.load(io.BytesIO(audio_bytes))
        
        if waveform.shape[0] > 1:
            waveform = waveform.mean(0, keepdim=True)

        if sr != 48000:
            waveform = torchaudio.functional.resample(waveform, sr, 48000)

        start_time = time.time()
        enhanced_audio = enhance(model, df_state, waveform, atten_lim_db = DENOISE_LEVEL)
        print("process: ", time.time()-start_time)
        
        if enhanced_audio.ndim == 2:
            audio_np = enhanced_audio.squeeze(0).cpu().numpy()
        else:
            audio_np = enhanced_audio.cpu().numpy()

        sr_orig = 48000
        sr_new = 16000
        audio_16k = resampy.resample(audio_np, sr_orig, sr_new)
        
        buf = io.BytesIO()
        sf.write(buf, audio_16k, sr_new, format='WAV')
        buf.seek(0)
        
        return Response(
            content=buf.getvalue(),
            media_type="audio/wav"
        )
    
    except Exception as e:
        import traceback
        error_msg = f"{str(e)}\n{traceback.format_exc()}"
        print(f"[SERVER ERROR] {error_msg}")
        return Response(
            content=error_msg,
            status_code=500,
            media_type="text/plain"
        )
