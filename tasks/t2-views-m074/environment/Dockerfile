FROM python:3.12.11-slim-bookworm

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libxrender1 libxext6 libsm6 libxcursor1 libxft2 libxinerama1 \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir --retries 10 --timeout 120 cadquery==2.8.0 scipy==1.15.3

WORKDIR /workspace
COPY inputs/ /workspace/inputs/
