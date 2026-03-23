FROM nvidia/cuda:12.4.1-cudnn-runtime-ubuntu22.04
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# ------------------------------------------------------------------
# Tắt kiểm tra GPG và chữ ký vì môi trường mạng của bạn đang chặn nó.
RUN echo 'Acquire::AllowInsecureRepositories "true";' > /etc/apt/apt.conf.d/99-insecure-repos && \
    echo 'Acquire::AllowDowngradeToInsecureRepositories "true";' >> /etc/apt/apt.conf.d/99-insecure-repos && \
    echo 'APT::Get::AllowUnauthenticated "true";' >> /etc/apt/apt.conf.d/99-insecure-repos
# ------------------------------------------------------------------

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    ca-certificates \
    gcc \
    python3.10 \
    python3-pip \
    python3-dev \
    python3-venv \
    libssl-dev \
    pkg-config \
 && rm -rf /var/lib/apt/lists/*

RUN ln -sf /usr/bin/python3 /usr/bin/python && \
    pip install --upgrade pip setuptools wheel python-multipart

RUN curl -sSf https://sh.rustup.rs | sh -s -- -y \
 && /root/.cargo/bin/rustup default stable

ENV CARGO_HOME=/root/.cargo
ENV RUSTUP_HOME=/root/.rustup
ENV PATH="$CARGO_HOME/bin:$PATH"

RUN python -m venv /opt/venv
ENV VIRTUAL_ENV=/opt/venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

# Install maturin (you can pin a version if desired)
RUN pip install --no-cache-dir maturin
RUN pip install \
        torch >=2.0 \
        torchaudio==2.1.0 \
        fastapi \
        icecream>=2 \
        loguru>=0.5 \
        numpy==1.26.4 \
        ptflops==0.7.2.2 \
        requests \
        packaging \
        sympy \
        python-multipart==0.0.20 \
        uvicorn==0.38.0 \
        soundfile==0.13.1 
# RUN  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -y
# RUN curl https://sh.rustup.rs -sSf | sh -s -- -y
WORKDIR /app
COPY . /app

# RUN . /app/.cargo/env

# RUN source /app/.cargo/env


COPY requirements.txt requirements.txt

RUN pip3 install --no-cache-dir -r requirements.txt
RUN maturin develop --release -m /app/pyDF/Cargo.toml
RUN maturin develop --release -m /app/libDF/Cargo.toml
