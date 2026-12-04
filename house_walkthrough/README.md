# 3D House Walkthrough – faceless YouTube video generator

Bina voice ke 3D house walkthrough video banata hai. Isme sirf footsteps, door creak, birds/wind aur room ambience ki aawaz hoti hai.

| File | Kaam |
|---|---|
| `build_scene.py` | Blender me ghar, furniture, lights aur camera walk banata hai, phir frames render karta hai |
| `make_audio.py` | Footsteps, door creak aur ambience synthesize karta hai (camera ke kadmon ke sath sync) |
| `compose.sh` | Frames + audio + title jod kar YouTube-ready MP4 banata hai |

## Kaise chalayein (Linux / Windows WSL / Mac)

Zaroorat: Blender 4.x, Python 3 + numpy, ffmpeg

```bash
OUT=./out
blender -b -P build_scene.py -- $OUT full        # frames render (GPU PC par kaafi fast)
python3 make_audio.py $OUT/steps.json $OUT/audio.wav
./compose.sh $OUT "Modern Glass House Tour"
```

- Jaldi preview ke liye `full` ki jagah `preview` likho (kam quality).
- 6 still images dekhne ke liye `still` likho.
- Server par (bina screen ke) command ke aage `xvfb-run -a` lagao.

## Har video alag kaise banayein
`build_scene.py` me ye cheezein badlo:
- `M = {...}`: rang aur materials (floor, walls, sofa)
- Furniture ki position, aur `random.seed(...)`
- `WP = [...]`: camera ka raasta (time, x, y, direction)
- Sun ka angle (`sun.rotation_euler`): subah, dopahar ya shaam ka mood

YouTube ki "reused content" policy se bachne ke liye har video me design, mood aur camera path alag rakho.
