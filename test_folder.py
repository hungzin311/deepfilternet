import os 
import subprocess
from tqdm import tqdm

FOLDER = ""

outputs = []
for filename in tqdm(os.listdir(FOLDER)):
    cmd = [
            "curl",
            "-X", "POST",
            "http://localhost:8053/denoise/",
            "-H", "accept: application/json",
            "-H", "Content-Type: multipart/form-data",
            "-F", "file=@" + FOLDER + "/" + filename
        ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    output = result.stdout
    outputs.append(output)

with open(FOLDER + "/denoised_assessment.txt", "w", encoding="utf-8") as f:
    for output in outputs:
        f.write(str(output) + "\n")

