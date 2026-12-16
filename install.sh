#!/usr/bin/env bash
set -e

sudo pacman -S --needed \
    python-fastapi \
    python-pydantic \
    python-requests \
    uvicorn \
    ollama

omarchy plugin add https://github.com/Patrick-Michael/mental_health_diagnosis.git --enable