"""Download Open-LLM-VTuber into vendor/ and write its conf.yaml.

Safe to re-run: do so after changing persona.txt or the options below.
"""

import argparse
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "vendor" / "Open-LLM-VTuber"
REPO = "https://github.com/Open-LLM-VTuber/Open-LLM-VTuber"
# Pinned: this is the version the newscaster was tested against.
COMMIT = "992309c0aa19845960228f880013d4685fde93b5"

EDGE_TTS = "edge-tts==7.4.2"


def git(*args: str) -> None:
    subprocess.run(["git", "-C", str(APP), *args], check=True)


def download() -> None:
    if not (APP / ".git").exists():
        APP.mkdir(parents=True, exist_ok=True)
        git("init", "-q")
        git("remote", "add", "origin", REPO)
    git("fetch", "-q", "--depth", "1", "origin", COMMIT)
    git("checkout", "-q", COMMIT)
    git("submodule", "update", "-q", "--init", "--depth", "1")


def build_config(template: dict, args: argparse.Namespace, persona: str) -> dict:
    template["system_config"]["enable_proxy"] = True
    character = template["character_config"]
    character.update(
        conf_name="us_news_host",
        conf_uid="us_news_host_001",
        human_name="Producer",
        persona_prompt=persona,
    )
    agent = character["agent_config"]
    settings = agent["agent_settings"]["basic_memory_agent"]
    settings["llm_provider"] = args.llm
    # No tools: viewer messages reach this model, so it gets nothing to act with.
    settings["use_mcpp"] = False
    settings["mcp_enabled_servers"] = []
    llm = agent["llm_configs"][args.llm]
    if args.llm == "claude_llm":
        # Open-LLM-VTuber fills this in from the environment at startup.
        llm["llm_api_key"] = "${ANTHROPIC_API_KEY}"
    if args.model:
        llm["model"] = args.model
    elif args.llm == "claude_llm":
        llm["model"] = "claude-opus-5-6"
    # The host never listens to a microphone. This engine loads no local model,
    # where the default would download a large one on first start.
    character["asr_config"]["asr_model"] = "groq_whisper_asr"
    character["asr_config"]["groq_whisper_asr"]["api_key"] = "unused"
    character["tts_config"]["tts_model"] = "edge_tts"
    character["tts_config"]["edge_tts"]["voice"] = args.voice
    return template


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--llm", choices=["claude_llm", "ollama_llm"], default="claude_llm")
    parser.add_argument("--model", help="model name for the chosen --llm")
    parser.add_argument("--voice", default="en-US-AvaMultilingualNeural")
    args = parser.parse_args()

    download()
    template = yaml.safe_load(
        (APP / "config_templates" / "conf.default.yaml").read_text(encoding="utf-8")
    )
    config = build_config(template, args, (ROOT / "persona.txt").read_text())
    (APP / "conf.yaml").write_text(
        yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8"
    )
    subprocess.run(["uv", "sync"], cwd=APP, check=True)
    # Microsoft rejects the older edge-tts that Open-LLM-VTuber locks (HTTP 403).
    # If the voice stops working again, a newer release is the first thing to try.
    # --python: otherwise uv may pick whichever environment launched this script.
    subprocess.run(
        ["uv", "pip", "install", "--python", ".venv", EDGE_TTS], cwd=APP, check=True
    )
    print("\nAvatar ready. Start it with: scripts/run_avatar.sh")


if __name__ == "__main__":
    main()
