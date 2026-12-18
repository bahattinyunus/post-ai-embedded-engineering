#!/usr/bin/env bash
# Reference zero-copy GStreamer camera pipelines (no CPU pixel memcpy).
set -euo pipefail

MODE="${1:-jetson}"

if [[ "$MODE" == "jetson" ]]; then
  echo "[INFO] Running Jetson NVMM zero-copy pipeline..."
  exec gst-launch-1.0 \
    nvarguscamerasrc sensor-id=0 ! \
    'video/x-raw(memory:NVMM),width=1920,height=1080,framerate=60/1,format=NV12' ! \
    nvvidconv ! \
    'video/x-raw(memory:NVMM),width=640,height=640,format=RGBA' ! \
    fakesink sync=false
elif [[ "$MODE" == "v4l2-dmabuf" ]]; then
  echo "[INFO] Running generic Linux V4L2 DMABuf zero-copy pipeline..."
  exec gst-launch-1.0 \
    v4l2src device=/dev/video0 io-mode=dmabuf ! \
    'video/x-raw,width=1280,height=720,framerate=30/1,format=NV12' ! \
    fakesink sync=false
else
  echo "Usage: $0 [jetson|v4l2-dmabuf]" >&2
  exit 1
fi
