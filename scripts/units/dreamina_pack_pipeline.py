"""End-to-end Dreamina Seedream 5.5 Direct Sprite Sheet Pipeline for StickmanWar
Pack 3 (Sylvan Emerald Guard) & Pack 4 (Inferno Magma Legion) — all 12 units, 70 animations.

Workflow:
  1. `masters` : Generate & download 12 isolated 2K Master Stills (pure #FF00FF bg, right-facing).
  2. `sheets`  : Generate & download 3K/4K 4x2 Sprite Sheets directly from each unit's Master Still.
  3. `pack`    : Key #FF00FF + 2-pass magenta despill, slice 4x2 grids, lock foot baseline & body
                 scale, map cleanly into exact UNIT_CLIPS frame counts, write manifest.json, and
                 render visual review boards for mandatory inspection.

Persists durable public identities (projectId, nodeId, submitId, resourceId, sha256) in
`drafts/image_recipes/dreamina_packs/job_state.json` (git-committable provenance; zero media committed).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"
STATE_PATH = ROOT / "drafts" / "image_recipes" / "dreamina_packs" / "job_state.json"
BRAIN = Path("C:/Users/Admin/.gemini/antigravity/brain/270746de-9600-4783-a73b-6eda5a7bbaed")
SCRATCH = BRAIN / "scratch" / "dreamina_packs"

PROJECT_ID = "b6bfeac5-85ff-4dfa-9f11-de762daecdd4"
REF_NODES = {
    "sylvan": "node_6y8zf0gjgg",
    "inferno": "node_mpw92z5yes",
}

BG_RULE = (
    "Pure flat solid uniform bright magenta #FF00FF chroma-key background across the entire image, "
    "ZERO gradients, ZERO grid lines, ZERO borders, ZERO boxes, ZERO numbers, ZERO text, "
    "ZERO ground floor line, ZERO cast shadow, ZERO other characters."
)

# Per-unit isolated 2K Master Still specifications
MASTER_SPECS: dict[str, dict[str, Any]] = {
    "sylvan/miner": {
        "pack": "sylvan", "unit": "miner", "target_h": 76, "dark_body": True,
        "desc": "matte jet-black stickman miner wearing a mossy emerald-green hooded cloak and leafy green backpack satchel, holding a wooden-handled iron mining pickaxe",
        "ref_label": "ONLY the MINER character (2nd figure from the left, labeled MINER)",
    },
    "sylvan/sword": {
        "pack": "sylvan", "unit": "sword", "target_h": 78, "dark_body": True,
        "desc": "matte jet-black stickman swordsman with flowing emerald-green neck scarf trailing left, curved glowing emerald crystal scimitar in right hand, and carved wooden kite shield with dark leaf emblem on front arm",
        "ref_label": "ONLY the SWORDSMAN character (3rd figure from the left, labeled SWORDSMAN)",
    },
    "sylvan/archer": {
        "pack": "sylvan", "unit": "archer", "target_h": 80, "dark_body": True,
        "desc": "matte jet-black stickman archer wearing a long emerald-green hooded cloak with bright cyan-emerald feather plume, quiver of emerald-fletched arrows on back, holding a curved wooden longbow aiming a glowing emerald-tipped arrow to the right",
        "ref_label": "ONLY the ARCHER character (4th figure from the left, labeled ARCHER)",
    },
    "sylvan/sparta": {
        "pack": "sylvan", "unit": "sparta", "target_h": 88, "dark_body": True,
        "desc": "matte jet-black stickman spearman crowned with wooden deer antlers on head, carrying a carved wooden kite shield inlaid with a glowing emerald crystal gem, holding a tall wooden spear tipped with a glowing emerald crystal blade",
        "ref_label": "ONLY the SPEARMAN character (5th figure from the left, labeled SPEARMAN)",
    },
    "sylvan/mage": {
        "pack": "sylvan", "unit": "mage", "target_h": 84, "dark_body": False,
        "desc": "hooded emerald-green druid stickman mage wearing flowing green forest robes, gripping wooden druid staffs topped with bright glowing emerald crystals",
        "ref_label": "ONLY the MAGE character (6th figure from the left, labeled MAGE)",
    },
    "sylvan/giant": {
        "pack": "sylvan", "unit": "giant", "target_h": 146, "dark_body": False,
        "desc": "massive towering ancient mossy stone-and-oak forest guardian colossus crowned with rugged stag antlers and a glowing emerald crystal visor core in a carved stone-bark helm, glowing emerald rune crystal embedded in chest, broad mossy shoulders, carrying a colossal timber war club lashed with a heavy grey stone boulder over his right shoulder",
        "ref_label": "a forest guardian Giant colossus inspired by the far-right GIANT's mossy club and emerald-stone palette (with an original carved mossy-stone antlered guardian helm and glowing emerald crystal core instead of a humanoid wood face)",
    },
    "inferno/miner": {
        "pack": "inferno", "unit": "miner", "target_h": 74, "dark_body": True,
        "desc": "matte jet-black stickman miner wearing a dark forged-iron visor helmet with glowing orange slit, carrying a dark leather sack overflowing with glowing molten orange-gold ore on his back, holding a dark iron mining pickaxe",
        "ref_label": "ONLY the Miner character (2nd figure from the left, labeled Miner)",
    },
    "inferno/sword": {
        "pack": "inferno", "unit": "sword", "target_h": 78, "dark_body": True,
        "desc": "matte jet-black stickman swordsman wearing a dark charcoal-obsidian flowing cape with glowing fiery orange hem trim, wielding a blazing molten fiery-orange curved broadsword held forward",
        "ref_label": "ONLY the Swordsman character (3rd figure from the left, labeled Swordsman)",
    },
    "inferno/archer": {
        "pack": "inferno", "unit": "archer", "target_h": 80, "dark_body": True,
        "desc": "matte jet-black stickman archer wearing a tattered fiery orange-red scarf and quiver of glowing arrows on back, holding a dark blackened-iron recurve bow aiming a flaming fire-tipped arrow to the right",
        "ref_label": "ONLY the Archer character (4th figure from the left, labeled Archer)",
    },
    "inferno/sparta": {
        "pack": "inferno", "unit": "sparta", "target_h": 88, "dark_body": True,
        "desc": "matte jet-black stickman halberdier carrying a tall jagged obsidian tower shield cracked with a bright glowing molten magma core, holding a tall blazing fire-bladed halberd spear",
        "ref_label": "ONLY the Spearman/Shield character (5th figure from the left, labeled Spearman/Shield)",
    },
    "inferno/mage": {
        "pack": "inferno", "unit": "mage", "target_h": 86, "dark_body": False,
        "desc": "levitating hooded dark ash-grey pyromancer mage in charred robes with glowing fiery orange hem trim, holding a blazing iron torch staff in back hand and conjuring a swirling orange fire spirit in raised front hand",
        "ref_label": "ONLY the floating Mage character (6th figure from the left, labeled Mage)",
    },
    "inferno/giant": {
        "pack": "inferno", "unit": "giant", "target_h": 148, "dark_body": False,
        "desc": "massive towering obsidian-armored magma giant juggernaut with glowing fiery orange lava cracks across horned dark-iron plate armor and helmet visor, gripping a colossal blazing molten lava warhammer",
        "ref_label": "ONLY the Giant armored magma juggernaut character (far right, labeled Giant)",
    },
}

# Direct 3K 4x2 Sprite Sheet definitions per unit (3 sheets per unit, 100% coverage of all UNIT_CLIPS)
def get_sheet_specs(unit_key: str) -> list[dict[str, str]]:
    spec = MASTER_SPECS[unit_key]
    pack, u, desc = spec["pack"], spec["unit"], spec["desc"]
    vfx = "glowing bright emerald-green crystal energy" if pack == "sylvan" else "blazing bright molten fiery-orange lava flame"

    common_hdr = (
        "2D game animation sprite sheet arranged in an exact clean 4 columns by 2 rows grid "
        "(8 distinct evenly spaced frames total, reading left-to-right top row then bottom row) "
        f"facing RIGHT of the exact pixel-art character from {{MASTER}}. "
        f"Every single frame shows the exact same {desc}, keeping identical crisp HD Hi-Bit pixel art style, "
        "identical weapon/shield/garment handedness (never flip or swap hands), and identical consistent body size across all 8 frames. "
    )
    common_ftr = (
        " Every pose sits cleanly centered inside its invisible grid cell with wide empty magenta margin on all sides "
        "so adjacent frames NEVER touch or overlap. " + BG_RULE
    )

    if u == "miner":
        return [
            {
                "sheet_id": "walk",
                "title": f"{pack.title()} Miner - Walk Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete smooth side-view WALK CYCLE carrying pickaxe facing RIGHT: "
                    "Top row frames 1-4: right leg forward step, passing stride, left leg lift, left leg forward reach; "
                    "Bottom row frames 5-8: left leg contact, passing stride, right leg lift, right leg reach looping cleanly back to frame 1."
                ) + common_ftr,
            },
            {
                "sheet_id": "mine",
                "title": f"{pack.title()} Miner - Mine Swing Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete side-view PICKAXE MINING SWING facing RIGHT: "
                    "Top row: Frame 1 ready stance, Frame 2 pull pickaxe back, Frame 3 raise pickaxe high overhead, Frame 4 powerful downward swing start; "
                    f"Bottom row: Frame 5 pickaxe strikes forward-low with small {vfx} impact spark burst, Frame 6 hold strike low, Frame 7 lift pickaxe back up, Frame 8 recover to ready stance."
                ) + common_ftr,
            },
            {
                "sheet_id": "idle_die",
                "title": f"{pack.title()} Miner - Idle & Die Sheet (4x2)",
                "prompt": common_hdr + (
                    "Top row (frames 1-4): subtle breathing IDLE stance holding pickaxe ready facing right (neutral, slight inhale lift, exhale settle, alert shift). "
                    "Bottom row (frames 5-8): DEFEAT DEATH FALL sequence facing right (Frame 5 hit stagger leaning backward, Frame 6 losing balance falling back, Frame 7 collapsing onto back, Frame 8 lying flat defeated on ground)."
                ) + common_ftr,
            },
        ]

    if u == "sword":
        return [
            {
                "sheet_id": "run",
                "title": f"{pack.title()} Swordsman - Run Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete smooth side-view RUN CYCLE facing RIGHT: "
                    "Top row frames 1-4: right leg forward contact, passing low stride, push-off stride, left leg reaching forward; "
                    "Bottom row frames 5-8: left leg forward contact, passing low stride, push-off stride, right leg reaching forward seamlessly looping back to frame 1. "
                    "Keep sword and shield/cape in the exact same hands on every single frame."
                ) + common_ftr,
            },
            {
                "sheet_id": "attack",
                "title": f"{pack.title()} Swordsman - Attack Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete dynamic side-view MELEE SWORD SLASH ATTACK facing RIGHT: "
                    "Top row: Frame 1 ready combat guard, Frame 2 crouch pulling sword back, Frame 3 windup raising sword high overhead, Frame 4 explosive lunge forward starting downward slash; "
                    f"Bottom row: Frame 5 peak diagonal forward slash with bright {vfx} crescent smear arc in front, Frame 6 full follow-through blade extended low-forward, Frame 7 recoil pulling blade back, Frame 8 clean recovery to guard."
                ) + common_ftr,
            },
            {
                "sheet_id": "idle_block_die",
                "title": f"{pack.title()} Swordsman - Idle, Block & Die Sheet (4x2)",
                "prompt": common_hdr + (
                    f"Top row (frames 1-4): Frame 1 neutral combat idle, Frame 2 breathing idle exhale, Frame 3 crouched defensive BLOCK stance bracing forward with subtle {vfx} guard shimmer, Frame 4 firm defensive brace. "
                    "Bottom row (frames 5-8): DEFEAT DEATH FALL sequence facing right (Frame 5 hit stagger recoiling back, Frame 6 falling backward dropping guard, Frame 7 collapsing to ground, Frame 8 lying flat defeated on ground)."
                ) + common_ftr,
            },
        ]

    if u == "archer":
        return [
            {
                "sheet_id": "run",
                "title": f"{pack.title()} Archer - Run Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete agile side-view RUN CYCLE carrying bow facing RIGHT: "
                    "Top row frames 1-4: right leg forward contact, passing stride, push-off stride, left leg forward reach; "
                    "Bottom row frames 5-8: left leg forward contact, passing stride, push-off stride, right leg reaching forward to loop cleanly back to frame 1."
                ) + common_ftr,
            },
            {
                "sheet_id": "attack",
                "title": f"{pack.title()} Archer - Bow Shot Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete side-view BOW AIM AND RELEASE ATTACK facing RIGHT: "
                    f"Top row: Frame 1 ready bow stance, Frame 2 reach arrow from quiver, Frame 3 nock {vfx} arrow onto bowstring, Frame 4 begin pulling bowstring back; "
                    f"Bottom row: Frame 5 full tension draw aiming right with glowing arrow tip, Frame 6 release shot with sharp {vfx} muzzle burst at bow front, Frame 7 bow follow-through recoil, Frame 8 lower bow back to ready stance."
                ) + common_ftr,
            },
            {
                "sheet_id": "idle_die",
                "title": f"{pack.title()} Archer - Idle & Die Sheet (4x2)",
                "prompt": common_hdr + (
                    "Top row (frames 1-4): calm breathing IDLE stance holding bow ready facing right (neutral, inhale lift, scarf/cloak breeze shift, exhale settle). "
                    "Bottom row (frames 5-8): DEFEAT DEATH FALL sequence facing right (Frame 5 hit stagger backward, Frame 6 falling backward, Frame 7 collapsing to knees/back, Frame 8 lying flat defeated on ground)."
                ) + common_ftr,
            },
        ]

    if u == "sparta":
        return [
            {
                "sheet_id": "run",
                "title": f"{pack.title()} Spearman - Run Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete disciplined side-view MARCH/RUN CYCLE facing RIGHT holding shield and upright spear/halberd: "
                    "Top row frames 1-4: right leg forward stride, passing stride, push-off stride, left leg reach; "
                    "Bottom row frames 5-8: left leg forward stride, passing stride, push-off stride, right leg reach looping cleanly back to frame 1. Keep shield and spear in identical hands on every frame."
                ) + common_ftr,
            },
            {
                "sheet_id": "jab_block",
                "title": f"{pack.title()} Spearman - Jab, Throw & Block Sheet (4x2)",
                "prompt": common_hdr + (
                    f"Top row (frames 1-4): rapid forward SPEAR THRUST JAB facing right (Frame 1 pull spear back ready, Frame 2 explosive horizontal forward spear lunge with sharp {vfx} pierce streak, Frame 3 full extension jab, Frame 4 pull spear back to guard). "
                    f"Bottom row (frames 5-8): Frame 5 raise spear high overhead angled to throw, Frame 6 full throwing release lunge forward, Frame 7 crouched fortress SHIELD BLOCK hunkering behind raised shield with {vfx} guard rim, Frame 8 firm shield block hold."
                ) + common_ftr,
            },
            {
                "sheet_id": "slash_die",
                "title": f"{pack.title()} Spearman - Slash, Idle & Die Sheet (4x2)",
                "prompt": common_hdr + (
                    f"Top row (frames 1-4): Frame 1 alert idle combat stance, Frame 2 windup raising weapon high for cleave, Frame 3 heavy downward cleave slash with bright {vfx} crescent smear arc, Frame 4 follow-through recovery. "
                    "Bottom row (frames 5-8): DEFEAT DEATH FALL sequence facing right (Frame 5 stagger backward, Frame 6 shield tipping as falling back, Frame 7 collapsing to ground, Frame 8 lying flat defeated on ground)."
                ) + common_ftr,
            },
        ]

    if u == "mage":
        return [
            {
                "sheet_id": "walk_fly",
                "title": f"{pack.title()} Mage - Walk & Fly Sheet (4x2)",
                "prompt": common_hdr + (
                    "Top row (frames 1-4): smooth gliding robe WALK/HOVER movement facing right (robes swaying gently forward step-by-step, staffs bobbing smoothly). "
                    f"Bottom row (frames 5-8): elevated LEVITATING FLIGHT facing right, leaning forward dynamically above ground with flowing robes and bright {vfx} trailing wisps beneath hem."
                ) + common_ftr,
            },
            {
                "sheet_id": "cast",
                "title": f"{pack.title()} Mage - Spell Cast Sheet (4x2)",
                "prompt": common_hdr + (
                    "Complete side-view MAGIC SPELL CASTING facing RIGHT: "
                    f"Top row: Frame 1 ready casting stance, Frame 2 raise staff/hands channeling {vfx} sparks, Frame 3 hover higher gathering bright glowing magic orb in front, Frame 4 peak charged aura glowing brightly; "
                    f"Bottom row: Frame 5 thrust arms/staff forward unleashing blazing {vfx} spell wave burst, Frame 6 radiant spell release follow-through, Frame 7 aura fading lowering arms, Frame 8 settle cleanly back to ready stance."
                ) + common_ftr,
            },
            {
                "sheet_id": "idle_die",
                "title": f"{pack.title()} Mage - Idle & Die Sheet (4x2)",
                "prompt": common_hdr + (
                    f"Top row (frames 1-4): serene floating/standing IDLE loop facing right with gentle robe sway and orbiting {vfx} sparks. "
                    "Bottom row (frames 5-8): DEFEAT DEATH FALL sequence facing right (Frame 5 hit recoil staggering back, Frame 6 losing levitation falling backward, Frame 7 collapsing onto robes, Frame 8 lying flat defeated on ground)."
                ) + common_ftr,
            },
        ]

    # giant
    return [
        {
            "sheet_id": "walk",
            "title": f"{pack.title()} Giant - Heavy Walk Sheet (4x2)",
            "prompt": common_hdr + (
                "Complete heavy lumbering side-view GIANT WALK CYCLE facing RIGHT: "
                "Top row frames 1-4: heavy right foot step forward, massive weight shift passing, lifting left foot high, left foot reaching forward; "
                "Bottom row frames 5-8: heavy left foot plant, weight shift passing, lifting right foot high, right foot reaching forward looping cleanly back to frame 1."
            ) + common_ftr,
        },
        {
            "sheet_id": "smash",
            "title": f"{pack.title()} Giant - Overhead Smash Sheet (4x2)",
            "prompt": common_hdr + (
                "Complete devastating side-view GIANT OVERHEAD WEAPON SMASH facing RIGHT: "
                "Top row: Frame 1 heavy standing guard, Frame 2 rear back gripping giant weapon, Frame 3 hoist colossal club/hammer high overhead with both hands, Frame 4 start thunderous downward swing; "
                f"Bottom row: Frame 5 explosive downward slam striking ground in front with bright {vfx} smash arc and ground shockwave burst, Frame 6 heavy ground impact hold, Frame 7 wrenching giant weapon back up, Frame 8 recover to standing guard."
            ) + common_ftr,
        },
        {
            "sheet_id": "stomp_die",
            "title": f"{pack.title()} Giant - Stomp, Idle & Die Sheet (4x2)",
            "prompt": common_hdr + (
                f"Top row (frames 1-4): Frame 1 breathing idle stance, Frame 2 raising massive front leg high preparing stomp, Frame 3 thunderous foot STOMP slamming ground with bright {vfx} ring burst at feet, Frame 4 heavy stomp recovery. "
                "Bottom row (frames 5-8): DEFEAT DEATH COLLAPSE facing right (Frame 5 staggered leaning backward, Frame 6 dropping to knees tilting back, Frame 7 massive topple backward, Frame 8 lying flat defeated on ground)."
            ) + common_ftr,
        },
    ]


# ---------------------------------------------------------------------------
# Dreamina CLI helpers & durable job state
# ---------------------------------------------------------------------------

def load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {
        "schema": "stickman-war.dreamina-pack-job.v1",
        "projectId": PROJECT_ID,
        "webUrl": f"https://dreamina.capcut.com/ai-tool/ai-canvas/{PROJECT_ID}",
        "referenceNodes": REF_NODES,
        "masters": {
            "sylvan/sword": {
                "nodeId": "node_366g0mjb6j",
                "submitId": "4892d65c-0618-4a74-87b0-ecc75417c5c1",
                "resourceId": "876ff8d3-2d58-40de-bdce-d8983a323156",
                "localPath": str(BRAIN / "scratch" / "pilot_sylvan_sword" / "master.png"),
                "sha256": "a998803ccbc4aad76e8cf7f87db41c5528ff6e10fc8bd24681c7963fff5f2649",
                "model": "seedream_5.5",
                "ratio": "1:1",
                "resolution": "2K",
                "creditsMax": 23,
            }
        },
        "sheets": {
            "sylvan/sword/run": {
                "nodeId": "node_pg4z19gjwv",
                "submitId": "dbe6ee43-39af-4838-8799-f7652b215798",
                "resourceId": "3fb88ea8-002e-4f75-9cc1-2bd455cba399",
                "localPath": str(BRAIN / "scratch" / "pilot_sylvan_sword" / "run_sheet_raw.png"),
                "sha256": "5117df6552aad859588a06f0806509a71757a43bce654e31a2d1dc20c9fada89",
                "model": "seedream_5.5",
                "ratio": "16:9",
                "resolution": "3K",
                "creditsMax": 41,
                "skipIndices": [6],
            },
            "sylvan/sword/attack": {
                "nodeId": "node_kc0thcn3s5",
                "submitId": "81d6bad9-d616-4ec8-9136-dc6483430c95",
                "resourceId": "4c36ddd7-6904-4bf2-9d2c-a919eb640674",
                "localPath": str(BRAIN / "scratch" / "pilot_sylvan_sword" / "attack_sheet_raw.png"),
                "sha256": "0d1f9f40e0fcfda7c948c1928d78c59e4bed48477e2a8d881fb7af0fabe14c0a",
                "model": "seedream_5.5",
                "ratio": "16:9",
                "resolution": "3K",
                "creditsMax": 41,
                "skipIndices": [],
            },
        },
    }


def save_state(state: dict[str, Any]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run_cli(args: list[str]) -> dict[str, Any]:
    cmd = ["dreamina-canvas", *args, "--format", "json"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = proc.stdout.strip()
    if not out:
        raise RuntimeError(f"dreamina-canvas failed (rc={proc.returncode}): {proc.stderr.strip()}")
    # Parse last JSON object if multiple lines
    for line in reversed(out.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            data = json.loads(line)
            if not data.get("ok"):
                raise RuntimeError(f"CLI error for {' '.join(args[:4])}: {json.dumps(data)}")
            return data
    raise RuntimeError(f"No JSON returned: {out[:400]}")


def create_and_run_image(
    title: str,
    prompt: str,
    ref_node_id: str,
    ratio: str,
    resolution: str,
    existing: dict[str, Any] | None = None,
) -> dict[str, Any]:
    rec = dict(existing or {})
    if not rec.get("nodeId"):
        res = run_cli([
            "node", "create", "image",
            "--project-id", PROJECT_ID,
            "--title", title,
            "--mode", "i2i",
            "--model", "seedream_5.5",
            "--ratio", ratio,
            "--resolution", resolution,
            "--count", "1",
            "--ref", f"node:{ref_node_id}",
            "--prompt", prompt,
        ])
        rec["nodeId"] = res["data"]["node"]["nodeId"]
        rec["model"] = "seedream_5.5"
        rec["ratio"] = ratio
        rec["resolution"] = resolution
        rec["prompt"] = prompt

    if not rec.get("submitId"):
        q = run_cli(["node", "quote", "--project-id", PROJECT_ID, "--node-id", rec["nodeId"]])
        rec["creditsMax"] = q["data"]["totalMaxCredits"]
        if q["data"].get("confirmationRequired"):
            raise RuntimeError(f"Unexpected confirmationRequired for single node {rec['nodeId']} ({rec['creditsMax']} credits)")
        rr = run_cli(["node", "run", "--project-id", PROJECT_ID, "--node-id", rec["nodeId"]])
        item = rr["data"]["items"][0]
        rec["submitId"] = item["submitId"]
        if item.get("resources"):
            rec["resourceId"] = item["resources"][0]["resourceId"]
    return rec


def wait_and_download(rec: dict[str, Any], out_path: Path) -> dict[str, Any]:
    if not (rec.get("localPath") and Path(rec["localPath"]).exists() and Path(rec["localPath"]).stat().st_size > 10000):
        w = run_cli([
            "operation", "wait", rec["submitId"],
            "--project-id", PROJECT_ID,
            "--timeout", "8m",
            "--interval", "4s",
        ])
        resources = w["data"].get("resources") or []
        if not resources or resources[0].get("state") != "succeeded":
            raise RuntimeError(f"Operation failed for {rec.get('nodeId')}: {json.dumps(w)}")
        rec["resourceId"] = resources[0]["resourceId"]
        rec["width"] = resources[0].get("width")
        rec["height"] = resources[0].get("height")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.exists():
            out_path.unlink()
        dl = run_cli([
            "resource", "download", rec["resourceId"],
            "--project-id", PROJECT_ID,
            "--output", str(out_path),
        ])
        rec["localPath"] = dl["data"]["path"]
        rec["sha256"] = dl["data"]["sha256"]
        rec["bytes"] = dl["data"]["size"]
    return rec


# ---------------------------------------------------------------------------
# Stage 1: Generate all 12 Master Stills
# ---------------------------------------------------------------------------

def cmd_masters(redo: set[str], packs: set[str]) -> None:
    state = load_state()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    todo: list[str] = []
    for key, spec in MASTER_SPECS.items():
        if packs and spec["pack"] not in packs:
            continue
        if key in redo:
            state["masters"].pop(key, None)
        rec = state["masters"].get(key)
        if not rec or not rec.get("localPath") or not Path(rec["localPath"]).exists():
            todo.append(key)

    print(f"[masters] {len(todo)} master still(s) to generate/download...")
    # Submit in clean batches of 4
    for i in range(0, len(todo), 4):
        batch = todo[i:i + 4]
        for key in batch:
            spec = MASTER_SPECS[key]
            ref_id = REF_NODES[spec["pack"]]
            prompt = (
                f"Isolate {spec['ref_label']} from {{{{node:{ref_id}}}}} as a single standalone 2D game sprite character. "
                "Strict side-view facing RIGHT, combat-ready standing idle pose, centered with generous empty margin on all four sides "
                "(character occupies about 52% of frame height, feet near 78% from top so wide weapon swings and running strides never clip borders). "
                f"Crisp HD Hi-Bit 2D pixel art with clean 1px dark outlines matching the exact design: {spec['desc']}. "
                + BG_RULE
            )
            title = f"{spec['pack'].title()} {spec['unit'].title()} - Master Still"
            rec = create_and_run_image(title, prompt, ref_id, "1:1", "2K", state["masters"].get(key))
            state["masters"][key] = rec
            save_state(state)
            print(f"  submitted {key} -> node={rec['nodeId']} submit={rec['submitId']} ({rec.get('creditsMax')} cr)")

        def _finish(k: str) -> tuple[str, dict[str, Any]]:
            p, u = k.split("/")
            out_p = SCRATCH / p / u / "master.png"
            return k, wait_and_download(state["masters"][k], out_p)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for k, updated in ex.map(_finish, batch):
                state["masters"][k] = updated
                save_state(state)
                print(f"  done {k} -> {updated['localPath']} ({updated.get('width')}x{updated.get('height')})")

    render_masters_review(state)


def render_masters_review(state: dict[str, Any]) -> None:
    units = ["miner", "sword", "archer", "sparta", "mage", "giant"]
    im = Image.new("RGBA", (1240, 460), (20, 28, 40, 255))
    d = ImageDraw.Draw(im)
    for row, pack in enumerate(["sylvan", "inferno"]):
        oy = 14 + row * 224
        d.text((16, oy), f"{pack.upper()} — 6 ISOLATED 2K DREAMINA MASTER STILLS (SEEDREAM 5.5)", fill=(238, 198, 112, 255))
        for col, u in enumerate(units):
            ox = 16 + col * 202
            key = f"{pack}/{u}"
            rec = state["masters"].get(key, {})
            lp = rec.get("localPath")
            d.rectangle((ox, oy + 20, ox + 194, oy + 214), fill=(32, 42, 56, 255), outline=(72, 92, 116, 255))
            if lp and Path(lp).exists():
                src = Image.open(lp).convert("RGBA")
                src = _wipe_ai_badge(src)
                keyed = key_magenta_despill(src)
                bb = keyed.getbbox()
                if bb:
                    c = keyed.crop(bb)
                    sc = min(176 / max(1, c.width), 176 / max(1, c.height))
                    c = c.resize((max(4, round(c.width * sc)), max(4, round(c.height * sc))), Image.Resampling.BOX)
                    d.rectangle((ox + 2, oy + 22, ox + 192, oy + 212), fill=(192, 222, 234, 255))
                    im.alpha_composite(c, (ox + (194 - c.width) // 2, oy + 208 - c.height))
    out = BRAIN / "dreamina_12_masters_review.png"
    im.save(out)
    print(f"Saved 12-master review board -> {out}")


# ---------------------------------------------------------------------------
# Stage 2: Generate all 3K 4x2 Sprite Sheets
# ---------------------------------------------------------------------------

def cmd_sheets(redo: set[str], packs: set[str], only_units: set[str]) -> None:
    state = load_state()
    todo: list[tuple[str, str, dict[str, str]]] = []
    for unit_key, spec in MASTER_SPECS.items():
        if packs and spec["pack"] not in packs:
            continue
        if only_units and unit_key not in only_units and spec["unit"] not in only_units:
            continue
        if unit_key not in state["masters"]:
            raise RuntimeError(f"Master still missing for {unit_key}; run `masters` first.")
        for sspec in get_sheet_specs(unit_key):
            skey = f"{unit_key}/{sspec['sheet_id']}"
            if skey in redo:
                state["sheets"].pop(skey, None)
            rec = state["sheets"].get(skey)
            if not rec or not rec.get("localPath") or not Path(rec["localPath"]).exists():
                todo.append((skey, unit_key, sspec))

    print(f"[sheets] {len(todo)} sprite sheet(s) to generate/download...")
    for i in range(0, len(todo), 4):
        batch = todo[i:i + 4]
        for skey, unit_key, sspec in batch:
            master_nid = state["masters"][unit_key]["nodeId"]
            prompt = sspec["prompt"].replace("{MASTER}", f"{{{{node:{master_nid}}}}}")
            rec = create_and_run_image(sspec["title"], prompt, master_nid, "16:9", "3K", state["sheets"].get(skey))
            state["sheets"][skey] = rec
            save_state(state)
            print(f"  submitted {skey} -> node={rec['nodeId']} submit={rec['submitId']} ({rec.get('creditsMax')} cr)")

        def _finish(item: tuple[str, str, dict[str, str]]) -> tuple[str, dict[str, Any] | None, str | None]:
            skey, unit_key, sspec = item
            p, u = unit_key.split("/")
            out_p = SCRATCH / p / u / f"{sspec['sheet_id']}_sheet_raw.png"
            try:
                return skey, wait_and_download(state["sheets"][skey], out_p), None
            except Exception as exc:
                return skey, None, str(exc)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            for skey, updated, err in ex.map(_finish, batch):
                if err:
                    print(f"  FAILED {skey}: {err}")
                    state["sheets"][skey]["failed"] = err
                    save_state(state)
                elif updated is not None:
                    state["sheets"][skey] = updated
                    save_state(state)
                    print(f"  done {skey} -> {updated['localPath']} ({updated.get('width')}x{updated.get('height')})")


# ---------------------------------------------------------------------------
# Stage 3: Key + 2-Pass Magenta Despill + Slice + Align + Pack Game Sheets
# ---------------------------------------------------------------------------

def _wipe_ai_badge(im: Image.Image) -> Image.Image:
    arr = np.array(im.convert("RGBA"))
    h, w = arr.shape[:2]
    bw = min(240, w // 12)
    bh = min(200, h // 9)
    # Sample top-right corner (guaranteed pure background, never hits a Giant's club!)
    arr[:bh, :bw] = arr[4, max(0, w - 5)]
    return Image.fromarray(arr, "RGBA")


def key_magenta_despill(im: Image.Image) -> Image.Image:
    """Cleanly key pure #FF00FF magenta background AND neutralize any 1px pink edge fringe
    so black outlines stay 100% pure jet-black over BOTH light sky and dark obsidian maps."""
    arr = np.array(im.convert("RGBA"), dtype=np.int16)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    mag_excess = ((r + b) // 2) - g
    # Hard background removal
    is_bg = (mag_excess > 66) & (r > 120) & (b > 100)
    out = arr.copy()
    out[is_bg, 3] = 0
    # Clear light translucent magenta halo pixels around character
    halo = (out[:, :, 3] > 0) & (mag_excess > 30) & (r > 90) & (b > 80)
    out[halo, 3] = 0
    # Pass 2 Despill: neutralize faint purple/magenta tint on remaining dark/edge pixels
    # (Preserves warm orange/red flames where R >> B and emerald green where G > R,B!)
    fg = out[:, :, 3] > 0
    pinkish = fg & (mag_excess > 12) & (b > g + 10) & (r > g + 10)
    if np.any(pinkish):
        # Clamp excess R and B down toward G so dark outlines turn crisp neutral black/charcoal
        cap = np.clip(g + 8, 0, 255)
        out[pinkish, 0] = np.minimum(out[pinkish, 0], cap[pinkish])
        out[pinkish, 2] = np.minimum(out[pinkish, 2], cap[pinkish])
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def slice_4x2(sheet_path: Path) -> list[Image.Image]:
    raw = _wipe_ai_badge(Image.open(sheet_path).convert("RGBA"))
    W, H = raw.size
    cw, ch = W // 4, H // 2
    out: list[Image.Image] = []
    for ry in range(2):
        for cx in range(4):
            crop = raw.crop((cx * cw, ry * ch, (cx + 1) * cw, (ry + 1) * ch))
            keyed = key_magenta_despill(crop)
            # Clear any tiny stray slash/spark sliver (< 24px wide) touching the far-left or far-right cell seam
            karr = np.array(keyed)
            karr[:, :18, 3] = 0
            karr[:, -18:, 3] = 0
            out.append(Image.fromarray(karr, "RGBA"))
    return out


def align_cells(
    cells: list[Image.Image],
    ref_h_src: int,
    target_h: int,
    cell_wh: tuple[int, int],
    anchor: tuple[int, int],
    *,
    dark_body: bool = True,
    is_die: bool = False,
    y_offset: int = 0,
) -> list[Image.Image]:
    sc = target_h / max(1, ref_h_src)
    cw, ch = cell_wh
    ax, ay = anchor
    frames: list[Image.Image] = []
    for keyed in cells:
        bb = keyed.getbbox()
        if not bb:
            frames.append(Image.new("RGBA", (cw, ch), (0, 0, 0, 0)))
            continue
        crop = keyed.crop(bb)
        nw = max(4, round(crop.width * sc))
        nh = max(4, round(crop.height * sc))
        down = crop.resize((nw, nh), Image.Resampling.BOX)
        darr = np.array(down, dtype=np.int16)
        darr[:, :, 3] = np.where(darr[:, :, 3] >= 115, 255, 0)
        # Final 1x despill guard
        fg = darr[:, :, 3] > 0
        r, g, b = darr[:, :, 0], darr[:, :, 1], darr[:, :, 2]
        mag = ((r + b) // 2) - g
        pink = fg & (mag > 12) & (b > g + 10) & (r > g + 10)
        if np.any(pink):
            cap = np.clip(g + 6, 0, 255)
            darr[pink, 0] = np.minimum(darr[pink, 0], cap[pink])
            darr[pink, 2] = np.minimum(darr[pink, 2], cap[pink])
        down = Image.fromarray(np.clip(darr, 0, 255).astype(np.uint8), "RGBA")

        # Anchor horizontally on core body mass & vertically on feet
        if dark_body and not is_die:
            mask = fg & (r < 52) & (g < 52) & (b < 52)
        else:
            mask = fg
        if not np.any(mask):
            mask = fg
        xs = np.where(mask)[1]
        ys = np.where(mask)[0]
        cx_body = int(np.median(xs)) if len(xs) > 0 else nw // 2
        foot_y = int(np.max(ys)) + 1 if len(ys) > 0 else nh

        fr = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        px = max(2, min(cw - nw - 2, ax - cx_body))
        py = max(2, min(ch - nh - 2, ay - foot_y + y_offset))
        fr.alpha_composite(down, (px, py))
        frames.append(fr)
    return frames


def resample_frames(frames: list[Image.Image], target_n: int, mode: str = "linear") -> list[Image.Image]:
    if not frames:
        raise ValueError("Empty frame list")
    if len(frames) == target_n:
        return frames
    if mode == "pingpong":
        # Smooth breathing loop: 0,1,2,3,2,1,...
        seq = list(frames) + list(reversed(frames[1:-1])) if len(frames) > 2 else list(frames)
        return [seq[i % len(seq)] for i in range(target_n)]
    if mode == "die":
        # Hold final ground pose cleanly
        out = []
        for i in range(target_n):
            idx = min(len(frames) - 1, int(round(i * (len(frames) - 1) / max(1, target_n - 1))))
            out.append(frames[idx])
        return out
    # Linear evenly spaced sampling (ideal for run/walk/attack/cast/smash)
    out = []
    for i in range(target_n):
        idx = min(len(frames) - 1, int(i * len(frames) / target_n))
        out.append(frames[idx])
    return out


def pack_unit(state: dict[str, Any], unit_key: str) -> dict[str, Image.Image]:
    spec = MASTER_SPECS[unit_key]
    pack, u = spec["pack"], spec["unit"]
    is_giant = (u == "giant")
    cell = (288, 240) if is_giant else (192, 160)
    anchor = (114, 214) if is_giant else (84, 142)
    target_h = spec["target_h"]
    dark_body = spec["dark_body"]

    # Load all 3 raw 4x2 sheets for this unit
    raw_sheets: dict[str, list[Image.Image]] = {}
    ref_heights: list[int] = []
    for sspec in get_sheet_specs(unit_key):
        sid = sspec["sheet_id"]
        skey = f"{unit_key}/{sid}"
        rec = state["sheets"].get(skey)
        if not rec or not rec.get("localPath") or not Path(rec["localPath"]).exists():
            raise RuntimeError(f"Missing downloaded sheet {skey}; run `sheets` first.")
        cells = slice_4x2(Path(rec["localPath"]))
        skip = set(rec.get("skipIndices") or [])
        raw_sheets[sid] = [c for idx, c in enumerate(cells) if idx not in skip]
        # Sample frame 0 height from non-die sheets to lock consistent reference height
        bb0 = cells[0].getbbox()
        if bb0:
            ref_heights.append(bb0[3] - bb0[1])

    # Median frame-0 height across sheets keeps character scale rock-solid across all actions!
    ref_h = int(np.median(ref_heights)) if ref_heights else 500

    def al(cells: list[Image.Image], *, is_die: bool = False, y_off: int = 0) -> list[Image.Image]:
        return align_cells(cells, ref_h, target_h, cell, anchor, dark_body=dark_body, is_die=is_die, y_offset=y_off)

    # Map cleanly to exact UNIT_CLIPS action names & frame counts!
    actions: list[tuple[str, int, int, bool, list[Image.Image]]] = []

    if u == "miner":
        walk_f = al(raw_sheets["walk"])
        mine_f = al(raw_sheets["mine"])
        id_raw = raw_sheets["idle_die"]
        idle_f = al(id_raw[:4])
        die_f = al(id_raw[4:], is_die=True)
        actions = [
            ("idle", 6, 10, True, resample_frames(idle_f, 6, "pingpong")),
            ("walk", 10, 14, True, resample_frames(walk_f, 10, "linear")),
            ("mine", 10, 14, True, resample_frames(mine_f, 10, "linear")),
            ("die", 8, 12, False, resample_frames(die_f, 8, "die")),
        ]
    elif u == "sword":
        run_f = al(raw_sheets["run"])
        atk_f = al(raw_sheets["attack"])
        ibd_raw = raw_sheets["idle_block_die"]
        idle_f = al(ibd_raw[:2] + [raw_sheets["attack"][0]])
        blk_f = al(ibd_raw[2:4])
        die_f = al(ibd_raw[4:], is_die=True)
        # Leap attack lifts windup+slash frames into an athletic airborne arc!
        leap_src = resample_frames(atk_f, 12, "linear")
        leap_f = []
        for idx, fr in enumerate(leap_src):
            dy = round(-np.sin(np.pi * idx / 11.0) * 26)
            lf = Image.new("RGBA", cell, (0, 0, 0, 0))
            lf.alpha_composite(fr, (0, dy))
            leap_f.append(lf)
        actions = [
            ("idle", 8, 10, True, resample_frames(idle_f, 8, "pingpong")),
            ("run", 10, 15, True, resample_frames(run_f, 10, "linear")),
            ("attack", 10, 18, False, resample_frames(atk_f, 10, "linear")),
            ("block", 6, 12, False, resample_frames(blk_f, 6, "pingpong")),
            ("leap_attack", 12, 16, False, leap_f),
            ("die", 8, 12, False, resample_frames(die_f, 8, "die")),
        ]
    elif u == "archer":
        run_f = al(raw_sheets["run"])
        atk_f = al(raw_sheets["attack"])
        id_raw = raw_sheets["idle_die"]
        idle_f = al(id_raw[:4])
        die_f = al(id_raw[4:], is_die=True)
        actions = [
            ("idle", 8, 10, True, resample_frames(idle_f, 8, "pingpong")),
            ("run", 10, 15, True, resample_frames(run_f, 10, "linear")),
            ("attack", 10, 16, False, resample_frames(atk_f, 10, "linear")),
            ("die", 8, 12, False, resample_frames(die_f, 8, "die")),
        ]
    elif u == "sparta":
        run_f = al(raw_sheets["run"])
        jb_raw = raw_sheets["jab_block"]
        jab_f = al(jb_raw[:4])
        thr_f = al(jb_raw[4:6] + [jb_raw[3]])
        blk_f = al(jb_raw[6:8])
        sd_raw = raw_sheets["slash_die"]
        idle_f = al([sd_raw[0], jb_raw[0], sd_raw[0]])
        sld_f = al(sd_raw[:4])
        die_f = al(sd_raw[4:], is_die=True)
        actions = [
            ("idle", 6, 10, True, resample_frames(idle_f, 6, "pingpong")),
            ("run", 8, 14, True, resample_frames(run_f, 8, "linear")),
            ("block", 8, 12, False, resample_frames(blk_f, 8, "pingpong")),
            ("jab", 6, 16, False, resample_frames(jab_f, 6, "linear")),
            ("throw", 8, 16, False, resample_frames(thr_f, 8, "linear")),
            ("draw_sword", 8, 14, False, resample_frames(sd_raw[:2] and al(sd_raw[:2]), 8, "linear")),
            ("slash_down", 8, 18, False, resample_frames(sld_f, 8, "linear")),
            ("slash_jab", 6, 16, False, resample_frames(jab_f, 6, "linear")),
            ("draw_spear", 8, 14, False, resample_frames(al([sd_raw[0], jb_raw[0]]), 8, "linear")),
            ("die", 8, 12, False, resample_frames(die_f, 8, "die")),
        ]
    elif u == "mage":
        wf_raw = raw_sheets["walk_fly"]
        walk_f = al(wf_raw[:4], y_off=-4)
        fly_f = al(wf_raw[4:], y_off=-14)
        cast_f = al(raw_sheets["cast"], y_off=-8)
        id_raw = raw_sheets["idle_die"]
        idle_f = al(id_raw[:4], y_off=-6)
        die_f = al(id_raw[4:], is_die=True)
        actions = [
            ("idle", 6, 10, True, resample_frames(idle_f, 6, "pingpong")),
            ("walk", 8, 12, True, resample_frames(walk_f, 8, "linear")),
            ("fly", 8, 14, True, resample_frames(fly_f, 8, "linear")),
            ("cast_single", 8, 16, False, resample_frames(cast_f, 8, "linear")),
            ("cast_aoe", 10, 16, False, resample_frames(cast_f, 10, "linear")),
            ("die", 8, 12, False, resample_frames(die_f, 8, "die")),
        ]
    else:  # giant
        walk_f = al(raw_sheets["walk"])
        smash_f = al(raw_sheets["smash"])
        sd_raw = raw_sheets["stomp_die"]
        idle_f = al([sd_raw[0], raw_sheets["smash"][0]])
        stomp_f = al(sd_raw[:4])
        die_f = al(sd_raw[4:], is_die=True)
        actions = [
            ("idle", 6, 8, True, resample_frames(idle_f, 6, "pingpong")),
            ("walk", 10, 10, True, resample_frames(walk_f, 10, "linear")),
            ("smash", 10, 14, False, resample_frames(smash_f, 10, "linear")),
            ("stomp", 10, 14, False, resample_frames(stomp_f, 10, "linear")),
            ("die", 10, 11, False, resample_frames(die_f, 10, "die")),
        ]

    out_root = ASSETS / "units" / pack / u
    out_root.mkdir(parents=True, exist_ok=True)
    cw, ch = cell
    manifest_actions = []
    preview_samples: dict[str, Image.Image] = {}
    for name, _, fps, loop, frames in actions:
        act_dir = out_root / name
        act_dir.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGBA", (cw * len(frames), ch), (0, 0, 0, 0))
        for idx, fr in enumerate(frames):
            sheet.paste(fr, (idx * cw, 0))
        sheet.save(act_dir / f"{name}_sheet_1x.png")
        manifest_actions.append({
            "action": name,
            "frames": len(frames),
            "fps": fps,
            "loop": loop,
            "frameSize": [cw, ch],
            "anchor": [anchor[0], anchor[1]],
            "sheet": f"{name}/{name}_sheet_1x.png",
        })
        preview_samples[name] = frames[len(frames) // 2]

    manifest = {
        "pack": pack,
        "unit": u,
        "version": "v5_dreamina_sheet",
        "art_source": "dreamina_seedream_5.5_sheet",
        "canvas": [cw, ch],
        "actions": manifest_actions,
    }
    (out_root / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[pack] {unit_key}: packed {len(actions)} actions (ref_h={ref_h}, target_h={target_h})")
    return preview_samples


def cmd_pack(packs: set[str]) -> None:
    state = load_state()
    for pack in ("sylvan", "inferno"):
        if packs and pack not in packs:
            continue
        units = ["miner", "sword", "archer", "sparta", "mage", "giant"]
        # Build visual contact sheet: 6 rows (1 per unit) x 4 columns (IDLE, RUN/WALK, PEAK ATTACK, DIE)
        rev = Image.new("RGBA", (860, 1020), (20, 28, 40, 255))
        d = ImageDraw.Draw(rev)
        d.text((16, 12), f"{pack.upper()} PACK — DREAMINA 3K SPRITE SHEETS PACKED IN-GAME (IDLE · MOVE · ATTACK · DIE)", fill=(238, 198, 112, 255))
        move_act = {"miner": "walk", "sword": "run", "archer": "run", "sparta": "run", "mage": "fly", "giant": "walk"}
        atk_act = {"miner": ("mine", 5), "sword": ("attack", 5), "archer": ("attack", 6), "sparta": ("jab", 2), "mage": ("cast_single", 5), "giant": ("smash", 5)}
        for ridx, u in enumerate(units):
            unit_key = f"{pack}/{u}"
            pack_unit(state, unit_key)
            cw, ch = (288, 240) if u == "giant" else (192, 160)
            sc = 0.62 if u == "giant" else 0.90
            oy = 40 + ridx * 162
            d.text((16, oy), u.upper(), fill=(140, 226, 174, 255))
            cols = [
                ("idle", 0, (188, 220, 234, 255)),
                (move_act[u], 2, (188, 220, 234, 255)),
                (atk_act[u][0], atk_act[u][1], (38, 48, 64, 255)),
                ("die", 6, (38, 48, 64, 255)),
            ]
            for cidx, (aname, fidx, bgc) in enumerate(cols):
                ox = 92 + cidx * 188
                p = ASSETS / "units" / pack / u / aname / f"{aname}_sheet_1x.png"
                sh = Image.open(p).convert("RGBA")
                max_f = max(1, sh.width // cw)
                fi = min(fidx, max_f - 1)
                fr = sh.crop((fi * cw, 0, (fi + 1) * cw, ch))
                fr_sm = fr.resize((round(cw * sc), round(ch * sc)), Image.Resampling.NEAREST)
                d.rectangle((ox, oy + 14, ox + 180, oy + 156), fill=bgc, outline=(72, 92, 116, 255))
                rev.alpha_composite(fr_sm, (ox + (180 - fr_sm.width) // 2, oy + 154 - fr_sm.height))
        out = BRAIN / f"dreamina_{pack}_final_review.png"
        rev.save(out)
        print(f"Saved {pack} final review board -> {out}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["masters", "sheets", "pack"])
    ap.add_argument("--pack", action="append", default=[])
    ap.add_argument("--unit", action="append", default=[])
    ap.add_argument("--redo", action="append", default=[])
    args = ap.parse_args()
    packs = set(args.pack)
    redo = set(args.redo)
    if args.stage == "masters":
        cmd_masters(redo, packs)
    elif args.stage == "sheets":
        cmd_sheets(redo, packs, set(args.unit))
    elif args.stage == "pack":
        cmd_pack(packs)


if __name__ == "__main__":
    main()
