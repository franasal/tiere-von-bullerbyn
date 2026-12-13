#!/bin/sh
# Builds the group collages in public/animal-images/collage/ from the animal photos.
# Needs macOS (subject lifting in Vision, Xcode command line tools) and Python with Pillow and numpy.
# Run again after adding or changing an animal photo:  npm run build:collage
set -e
cd "$(dirname "$0")/../.."
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
PY="${PYTHON:-python3}"
"$PY" -c 'import PIL, numpy' 2>/dev/null || { echo "Pillow oder numpy fehlt: $PY -m pip install pillow numpy (oder PYTHON=/pfad/zu/python setzen)"; exit 1; }

swiftc -O scripts/collage/ausschneiden.swift -o "$TMP/ausschneiden" 2>/dev/null
set --
for f in public/animal-images/*/*.jpg public/animal-images/*/*.jpeg public/animal-images/*/*.png public/animal-images/*/*.webp; do
  [ -e "$f" ] || continue
  case "$f" in public/animal-images/collage/*) continue;; esac
  folder=$(basename "$(dirname "$f")"); name=$(basename "${f%.*}")
  mkdir -p "$TMP/cut/$folder"
  set -- "$@" "$f" "$TMP/cut/$folder/$name.png"
done
"$TMP/ausschneiden" "$@" | grep -v '^ok ' || true
"$PY" -W ignore scripts/collage/collage.py "$TMP/cut" public/animal-images/collage
