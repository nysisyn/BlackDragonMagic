#!/bin/sh
# the renderer, before anything else
gcc -O3 -march=native -ffast-math -shared -fPIC render.c -o render.so -lm
