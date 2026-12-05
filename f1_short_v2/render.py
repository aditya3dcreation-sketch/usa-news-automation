import os, sys, numpy as np
from multiprocessing import Pool
from PIL import Image
import world, ui_f1v2 as ui, scene
OUT = sys.argv[1]
def job(i):
    t = i / scene.FPS
    rgb, s, v, th = world.world_frame(t, 1000 + i)
    ui.overlay(rgb, t, v)
    Image.fromarray(rgb).save(f'{OUT}/f{i:04d}.png')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with Pool(4) as p: p.map(job, range(scene.NFRAMES), chunksize=8)
