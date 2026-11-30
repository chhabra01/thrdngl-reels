#!/usr/bin/env bash
# One-time setup per session: Python deps, fonts, Whisper model for VO sync.
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q pycairo sherpa-onnx numpy 2>/dev/null || pip install -q pycairo sherpa-onnx numpy
mkdir -p ~/.fonts && cp fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null
if [ ! -d /tmp/wb ]; then
  curl -sL -o /tmp/wb.tar.bz2 https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.tar.bz2
  mkdir -p /tmp/wb && tar xjf /tmp/wb.tar.bz2 -C /tmp/wb
fi
python3 -c "import cairo, sherpa_onnx; print('engine ready')"
