import torch, sys, json, os
from diffusers import AutoPipelineForText2Image
torch.set_num_threads(4)
OUT="/tmp/claude-0/s/320921871746/scratchpad/gen/scenes"; os.makedirs(OUT,exist_ok=True)
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", torch_dtype=torch.bfloat16, variant="fp16", low_cpu_mem_usage=True)
pipe.enable_attention_slicing(); pipe.vae.enable_tiling()
STY="Pixar style 3D animated movie still, octane render, unreal engine 5, cinematic warm lighting, highly detailed"
DOG="cute chubby beagle dog, tri-color coat black saddle tan face white muzzle, big glossy amber eyes, long floppy ears, single bright blue collar with round silver tag"
S={
 "s01":f"{STY}, {DOG}, sitting upright in a cozy holiday kitchen, pleading eyes staring up at a golden cheddar cheese cube held by a human hand, red and green bokeh lights",
 "s02":f"{STY}, {DOG}, sitting next to a giant golden cheddar cheese cube on a kitchen table, surprised face, warm kitchen, holiday lights bokeh",
 "s03":f"{STY}, {DOG}, on four legs, leaping forward to catch a piece of toast with open mouth, crumbs flying, cozy kitchen, dynamic action",
 "s04":f"{STY}, {DOG}, licking its lips next to a holiday dinner table with a glazed ham and gingerbread cookies, christmas lights, cozy home",
 "s05":f"{STY}, {DOG}, overweight belly, struggling to climb onto a cozy living room couch, front paws on cushion, funny effort expression",
 "s06":f"{STY}, many cute cartoon dogs of different breeds playing in a snowy city park, wide aerial view, winter evening, warm street lamps",
 "s07":f"{STY}, {DOG}, very happy smiling face, ears perked up, tail wagging, cozy holiday kitchen, warm golden light, joyful",
 "s08":f"{STY}, top-down view of a square bright green silicone lick mat with textured pattern, thin swirl of soft cream cheese spread on it, teaspoon beside it, wooden kitchen floor, food commercial lighting",
 "s09":f"{STY}, {DOG}, lying down on kitchen floor with tongue out licking cream cheese from a square bright green silicone lick mat, eyes half closed, content, warm light",
 "s10":f"{STY}, cute chubby beagle dog, tri-color coat black saddle tan face white muzzle, big glossy amber eyes, long floppy ears, one blue collar, sitting in front of a glowing decorated christmas tree in a cozy living room, looking straight at the camera with a head tilt, adorable",
}
SEEDS=[int(x) for x in os.environ.get("SEEDS","7").split(",")]
only=sys.argv[1:] or list(S)
for k in only:
    for seed in SEEDS:
        img=pipe(S[k],negative_prompt=None,num_inference_steps=4,guidance_scale=0.0,width=576,height=1024,generator=torch.Generator().manual_seed(seed)).images[0]
        img.save(f"{OUT}/{k}_{seed}.png"); print(k,seed,flush=True)
json.dump(S,open(f"{OUT}/prompts.json","w"),indent=1)
