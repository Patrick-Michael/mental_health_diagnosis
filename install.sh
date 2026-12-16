#!/usr/bin/env bash
set -e

packages=(
    python-fastapi
    python-pydantic
    python-requests
    uvicorn
    ollama
)

missing=()

for package in "${packages[@]}"; do
    if ! pacman -Q "$package" >/dev/null 2>&1; then
        missing+=("$package")
    fi
done

if (( ${#missing[@]} > 0 )); then
    sudo pacman -S --needed "${missing[@]}"
fi

omarchy plugin add https://github.com/Patrick-Michael/mental_health_diagnosis.git --enable