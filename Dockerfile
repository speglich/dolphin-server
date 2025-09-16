# CUDA 12.1 + cuDNN 8 + Ubuntu 22.04
FROM nvidia/cuda:12.1.1-cudnn8-devel-ubuntu22.04

# System deps
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    git git-lfs curl ca-certificates \
    python3 python3-pip python3-venv \
    ffmpeg libsm6 libxext6 libgl1 \
 && rm -rf /var/lib/apt/lists/*

# Ensure pip is up to date
RUN python3 -m pip install --no-cache-dir --upgrade pip

WORKDIR /app

# Clone Dolphin
RUN git clone https://github.com/ByteDance/Dolphin.git . && git lfs install

# Install PyTorch compiled for CUDA 12.1 + cuDNN 8
# Pin to compatible versions. Adjust as needed for your codebase.
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cu121 \
    torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0

# Project requirements
# If requirements.txt includes torch, remove it or ensure versions match the above.
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir fastapi "uvicorn[standard]" python-multipart huggingface-hub

# Download model (set HF_TOKEN as needed at runtime)
RUN huggingface-cli download ByteDance/Dolphin --local-dir ./hf_model

# App
COPY api_server.py .

EXPOSE 8000

# Optional: Make sure CUDA is visible at runtime. You still must run with --gpus all.
ENV NVIDIA_VISIBLE_DEVICES=all \
    NVIDIA_DRIVER_CAPABILITIES=compute,utility

CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "8000"]