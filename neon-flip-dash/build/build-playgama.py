#!/usr/bin/env python3
"""Build the Playgama version of the game from ../index.html (CrazyGames version).
Usage: python3 build/build-playgama.py   -> writes playgama/index.html, config and zip."""
import json, os, re, zipfile
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
adapter = open(os.path.join(root, 'build', 'playgama-adapter.js'), encoding='utf-8').read().strip()

tag = '<!-- SDK-TAG-START -->\n<!-- Playgama Bridge SDK (game also works without it) -->\n<script src="https://bridge.playgama.com/v2/stable/playgama-bridge.js"></script>\n<!-- SDK-TAG-END -->'
out, n1 = re.subn(r'<!-- SDK-TAG-START -->.*?<!-- SDK-TAG-END -->', lambda m: tag, src, flags=re.S)
out, n2 = re.subn(r'/\* SDK-ADAPTER-START \*/.*?/\* SDK-ADAPTER-END \*/', lambda m: adapter, out, flags=re.S)
assert n1 == 1 and n2 == 1, 'markers not found'
# bridge.platform can pause/mute; honour it in the audio volume
out = out.replace("apply(){ if(this.master) this.master.gain.value=(save.muted||this.adMuted)?0:.5; },",
                  "apply(){ if(this.master) this.master.gain.value=(save.muted||this.adMuted||this.platformMuted)?0:.5; },")

dst = os.path.join(root, 'playgama'); os.makedirs(dst, exist_ok=True)
open(os.path.join(dst, 'index.html'), 'w', encoding='utf-8').write(out)
config = {"advertisement": {"minimumDelayBetweenInterstitial": 60, "useBuiltInErrorPopup": False}}
open(os.path.join(dst, 'playgama-bridge-config.json'), 'w').write(json.dumps(config, indent=2) + '\n')
with zipfile.ZipFile(os.path.join(root, 'neon-flip-dash-playgama.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(os.path.join(dst, 'index.html'), 'index.html')
    z.write(os.path.join(dst, 'playgama-bridge-config.json'), 'playgama-bridge-config.json')
print('built playgama/index.html and neon-flip-dash-playgama.zip')
