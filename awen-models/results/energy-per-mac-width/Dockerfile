FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64
ENV DEBIAN_FRONTEND=noninteractive \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    OMP_NUM_THREADS=2 \
    MKL_NUM_THREADS=2 \
    TOKENIZERS_PARALLELISM=false \
    HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1 \
    CUDA_VISIBLE_DEVICES="" \
    PATH=/root/.cargo/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential ca-certificates curl git pkg-config && rm -rf /var/lib/apt/lists/*
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs -o /tmp/rustup.sh \
    && sh /tmp/rustup.sh -y --profile minimal --default-toolchain 1.99.1 \
    && rm /tmp/rustup.sh
WORKDIR /opt/build/awen
COPY requirements/cpu-py312.txt /tmp/cpu-py312.txt
RUN python -m pip install --require-hashes -r /tmp/cpu-py312.txt
COPY rust-toolchain.toml ./
COPY awen-spec ./awen-spec
COPY awen-compiler ./awen-compiler
COPY awen-native ./awen-native
COPY awen-ecosystem/python_awen ./awen-ecosystem/python_awen
COPY awen-models ./awen-models
RUN python -m pip install --no-deps ./awen-native ./awen-models ./awen-ecosystem/python_awen \
    && python -m pip check
WORKDIR /work
CMD ["bash"]
