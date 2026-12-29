#!/usr/bin/env python3
"""
Generator for Aetheria RPG v4.0.0 — Minecraft Java Edition 1.21.4 (Fabric, Yarn 1.21.4+build.8, NO GeckoLib).

Reads all 15 Bedrock `.geo.json` entity geometries from `AetheriaRPG_RP/models/entity/*.geo.json`
and generates:
  - `java-fabric/src/main/java/com/aetheria/entity/`
      * `ModEntities.java` (15 EntityTypes + DefaultAttributes + SpawnRestrictions)
      * `AetheriaBossEntity.java` (ServerBossBar + telegraphed 2-skill AI + safe mythic loot helper)
      * 4 Boss classes (`AncientGolemEntity`, `IgnisOverlordEntity`, `ShadowQueenEntity`, `EclipseArchonEntity`)
      * 8 Hostile mob classes (`CinderDemonEntity`, `MagmaCrawlerEntity`, `SoulReaperEntity`,
        `AetherValkyrieEntity`, `VoidWraithEntity`, `CrystalGolemEntity`, `GoblinScoutEntity`, `ShadowSkeletonEntity`)
      * `AetheriaNpcEntity.java` (interactive RPG NPC shared by `npc_elder`, `npc_merchant`, `npc_trainer`)
  - `java-fabric/src/main/java/com/aetheria/client/render/`
      * `AetheriaEntityRenderState.java`
      * `AetheriaMobRenderer.java`
      * `ModEntityRenderers.java`
      * `model/*.java` (15 native Minecraft 1.21.4 `EntityModel<AetheriaEntityRenderState>` classes)
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
GEO_DIR = ROOT / "AetheriaRPG_RP" / "models" / "entity"
TEX_SRC_DIR = ROOT / "AetheriaRPG_RP" / "textures" / "entity"
TEX_OUT_DIR = ROOT / "java-fabric" / "src" / "main" / "resources" / "assets" / "aetheria" / "textures" / "entity"
JAVA_BASE = ROOT / "java-fabric" / "src" / "main" / "java" / "com" / "aetheria"
ENTITY_DIR = JAVA_BASE / "entity"
RENDER_DIR = JAVA_BASE / "client" / "render"
MODEL_DIR = RENDER_DIR / "model"

# Canonical 15 entities in deterministic order
ENTITIES: list[dict[str, Any]] = [
    # 4 Monumental 3D Bosses
    {
        "id": "ancient_golem",
        "const": "ANCIENT_GOLEM",
        "entity_class": "AncientGolemEntity",
        "model_class": "AncientGolemModel",
        "kind": "boss",
        "width": 1.3,
        "height": 2.2,
        "shadow": 1.05,
        "fire_immune": False,
        "spawn_group": "MONSTER",
    },
    {
        "id": "ignis_overlord",
        "const": "IGNIS_OVERLORD",
        "entity_class": "IgnisOverlordEntity",
        "model_class": "IgnisOverlordModel",
        "kind": "boss",
        "width": 1.4,
        "height": 2.6,
        "shadow": 1.15,
        "fire_immune": True,
        "spawn_group": "MONSTER",
    },
    {
        "id": "shadow_queen",
        "const": "SHADOW_QUEEN",
        "entity_class": "ShadowQueenEntity",
        "model_class": "ShadowQueenModel",
        "kind": "boss",
        "width": 0.9,
        "height": 2.3,
        "shadow": 0.85,
        "fire_immune": False,
        "spawn_group": "MONSTER",
    },
    {
        "id": "eclipse_archon",
        "const": "ECLIPSE_ARCHON",
        "entity_class": "EclipseArchonEntity",
        "model_class": "EclipseArchonModel",
        "kind": "boss",
        "width": 1.0,
        "height": 2.5,
        "shadow": 0.95,
        "fire_immune": False,
        "spawn_group": "MONSTER",
    },
    # 8 Hostile Mobs
    {
        "id": "cinder_demon",
        "const": "CINDER_DEMON",
        "entity_class": "CinderDemonEntity",
        "model_class": "CinderDemonModel",
        "kind": "hostile",
        "width": 0.8,
        "height": 2.0,
        "shadow": 0.55,
        "fire_immune": True,
        "spawn_group": "MONSTER",
        "hp": 54.0,
        "speed": 0.29,
        "attack": 10.0,
        "kb_res": 0.15,
        "armor": 4.0,
        "drop": ("ignis_shard", 1, 2),
        "nether_spawn": True,
    },
    {
        "id": "magma_crawler",
        "const": "MAGMA_CRAWLER",
        "entity_class": "MagmaCrawlerEntity",
        "model_class": "MagmaCrawlerModel",
        "kind": "hostile",
        "width": 1.25,
        "height": 0.85,
        "shadow": 0.75,
        "fire_immune": True,
        "spawn_group": "MONSTER",
        "hp": 46.0,
        "speed": 0.34,
        "attack": 9.0,
        "kb_res": 0.10,
        "armor": 3.0,
        "drop": ("ignis_shard", 1, 2),
        "nether_spawn": True,
    },
    {
        "id": "soul_reaper",
        "const": "SOUL_REAPER",
        "entity_class": "SoulReaperEntity",
        "model_class": "SoulReaperModel",
        "kind": "hostile",
        "width": 0.85,
        "height": 2.1,
        "shadow": 0.55,
        "fire_immune": True,
        "spawn_group": "MONSTER",
        "hp": 62.0,
        "speed": 0.31,
        "attack": 12.0,
        "kb_res": 0.35,
        "armor": 5.0,
        "drop": ("ignis_shard", 1, 2),
        "nether_spawn": True,
    },
    {
        "id": "aether_valkyrie",
        "const": "AETHER_VALKYRIE",
        "entity_class": "AetherValkyrieEntity",
        "model_class": "AetherValkyrieModel",
        "kind": "hostile",
        "width": 0.75,
        "height": 2.0,
        "shadow": 0.50,
        "fire_immune": False,
        "spawn_group": "MONSTER",
        "hp": 68.0,
        "speed": 0.31,
        "attack": 12.0,
        "kb_res": 0.25,
        "armor": 6.0,
        "drop": ("aether_essence", 1, 2),
        "nether_spawn": False,
    },
    {
        "id": "void_wraith",
        "const": "VOID_WRAITH",
        "entity_class": "VoidWraithEntity",
        "model_class": "VoidWraithModel",
        "kind": "hostile",
        "width": 0.75,
        "height": 2.05,
        "shadow": 0.50,
        "fire_immune": False,
        "spawn_group": "MONSTER",
        "hp": 78.0,
        "speed": 0.30,
        "attack": 14.0,
        "kb_res": 0.30,
        "armor": 5.0,
        "drop": ("aether_essence", 1, 2),
        "nether_spawn": False,
    },
    {
        "id": "crystal_golem",
        "const": "CRYSTAL_GOLEM",
        "entity_class": "CrystalGolemEntity",
        "model_class": "CrystalGolemModel",
        "kind": "hostile",
        "width": 1.1,
        "height": 1.9,
        "shadow": 0.75,
        "fire_immune": False,
        "spawn_group": "MONSTER",
        "hp": 46.0,
        "speed": 0.22,
        "attack": 8.0,
        "kb_res": 0.55,
        "armor": 6.0,
        "drop": ("ambar", 1, 2),
        "nether_spawn": False,
    },
    {
        "id": "goblin_scout",
        "const": "GOBLIN_SCOUT",
        "entity_class": "GoblinScoutEntity",
        "model_class": "GoblinScoutModel",
        "kind": "hostile",
        "width": 0.6,
        "height": 1.5,
        "shadow": 0.40,
        "fire_immune": False,
        "spawn_group": "MONSTER",
        "hp": 18.0,
        "speed": 0.31,
        "attack": 4.0,
        "kb_res": 0.0,
        "armor": 1.0,
        "drop": ("ambar", 1, 1),
        "nether_spawn": False,
    },
    {
        "id": "shadow_skeleton",
        "const": "SHADOW_SKELETON",
        "entity_class": "ShadowSkeletonEntity",
        "model_class": "ShadowSkeletonModel",
        "kind": "hostile",
        "width": 0.7,
        "height": 1.9,
        "shadow": 0.48,
        "fire_immune": False,
        "spawn_group": "MONSTER",
        "hp": 28.0,
        "speed": 0.27,
        "attack": 6.0,
        "kb_res": 0.05,
        "armor": 2.0,
        "drop": ("mithril_nugget", 1, 2),
        "nether_spawn": False,
    },
    # 3 Interactive NPCs
    {
        "id": "npc_elder",
        "const": "NPC_ELDER",
        "entity_class": "AetheriaNpcEntity",
        "model_class": "NpcElderModel",
        "kind": "npc",
        "width": 0.7,
        "height": 1.9,
        "shadow": 0.48,
        "fire_immune": False,
        "spawn_group": "CREATURE",
    },
    {
        "id": "npc_merchant",
        "const": "NPC_MERCHANT",
        "entity_class": "AetheriaNpcEntity",
        "model_class": "NpcMerchantModel",
        "kind": "npc",
        "width": 0.7,
        "height": 1.9,
        "shadow": 0.48,
        "fire_immune": False,
        "spawn_group": "CREATURE",
    },
    {
        "id": "npc_trainer",
        "const": "NPC_TRAINER",
        "entity_class": "AetheriaNpcEntity",
        "model_class": "NpcTrainerModel",
        "kind": "npc",
        "width": 0.7,
        "height": 1.9,
        "shadow": 0.48,
        "fire_immune": False,
        "spawn_group": "CREATURE",
    },
]


def _fmt_f(val: float) -> str:
    if abs(val) < 1e-6:
        return "0.0F"
    s = f"{val:.4f}".rstrip("0").rstrip(".")
    if "." not in s:
        s += ".0"
    return s + "F"


def _cube_box_dims(cube: dict[str, Any]) -> tuple[int, int, int]:
    """Compute exact integer box-UV dimensions (dx, dy, dz) for Java ModelPart$Cuboid.

    Fractional Bedrock sizes (sx, sy, sz) are preserved geometrically via Dilation(ex, ey, ez)
    so ModelPart$Cuboid's UV unfold lands on exact integer pixel boundaries with zero edge bleed.
    """
    sx, sy, sz = [float(x) for x in cube["size"]]
    dx = max(1, int(math.floor(sx + 1e-6)))
    dy = max(1, int(math.floor(sy + 1e-6)))
    dz = max(1, int(math.floor(sz + 1e-6)))
    return dx, dy, dz


def _dominant_opaque_color(img: Image.Image) -> tuple[int, int, int, int]:
    """Return a solid fallback RGBA color from the entity's painted pixels."""
    rgba = img.convert("RGBA")
    px = rgba.load()
    w, h = rgba.size
    counts: dict[tuple[int, int, int], int] = {}
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a >= 128:
                key = (r, g, b)
                counts[key] = counts.get(key, 0) + 1
    if not counts:
        return (128, 128, 128, 255)
    best = max(counts.items(), key=lambda kv: kv[1])[0]
    return (best[0], best[1], best[2], 255)


def _crop_bedrock_face(
    src_img: Image.Image,
    cube: dict[str, Any],
    face: str,
    dx: int,
    dy: int,
    dz: int,
) -> Image.Image | None:
    """Extract the exact face pixels from a Bedrock PNG using per-face UV dict or box-UV list."""
    src_w, src_h = src_img.size
    uv = cube.get("uv", [0, 0])
    flip_x = False
    flip_y = False

    if isinstance(uv, dict):
        entry = uv.get(face)
        if not isinstance(entry, dict) or "uv" not in entry or "uv_size" not in entry:
            return None
        u0 = float(entry["uv"][0])
        v0 = float(entry["uv"][1])
        uw = float(entry["uv_size"][0])
        vh = float(entry["uv_size"][1])
        if uw < 0:
            flip_x = True
            u0 = u0 + uw
            uw = -uw
        if vh < 0:
            flip_y = True
            v0 = v0 + vh
            vh = -vh
    elif isinstance(uv, list) and len(uv) >= 2:
        bu, bv = float(uv[0]), float(uv[1])
        box_map = {
            "up": (bu + dz, bv, dx, dz),
            "down": (bu + dz + dx, bv, dx, dz),
            "west": (bu, bv + dz, dz, dy),
            "north": (bu + dz, bv + dz, dx, dy),
            "east": (bu + dz + dx, bv + dz, dz, dy),
            "south": (bu + 2 * dz + dx, bv + dz, dx, dy),
        }
        u0, v0, uw, vh = box_map[face]
    else:
        return None

    x0 = max(0, min(src_w - 1, int(round(u0))))
    y0 = max(0, min(src_h - 1, int(round(v0))))
    x1 = max(x0 + 1, min(src_w, int(round(u0 + max(1.0, uw)))))
    y1 = max(y0 + 1, min(src_h, int(round(v0 + max(1.0, vh)))))
    crop = src_img.crop((x0, y0, x1, y1))
    if flip_x:
        crop = crop.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if flip_y:
        crop = crop.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return crop


def _ensure_opaque_face(
    face_img: Image.Image | None,
    tw: int,
    th: int,
    fallback_rgba: tuple[int, int, int, int],
) -> Image.Image:
    """Resize face with NEAREST and guarantee opaque pixels (alpha-safe, zero invisible holes)."""
    if face_img is None or face_img.width <= 0 or face_img.height <= 0:
        return Image.new("RGBA", (tw, th), fallback_rgba)

    resized = face_img.resize((tw, th), Image.Resampling.NEAREST).convert("RGBA")
    px = resized.load()

    # Collect opaque coordinates inside this face
    opaque_pts: list[tuple[int, int, tuple[int, int, int]]] = []
    alpha_sum = 0
    for y in range(th):
        for x in range(tw):
            r, g, b, a = px[x, y]
            alpha_sum += a
            if a >= 128:
                opaque_pts.append((x, y, (r, g, b)))

    total = tw * th
    if not opaque_pts or (alpha_sum / max(1, total)) < 128.0:
        # Entire face landed on transparent pixels -> fill cleanly with fallback color
        if not opaque_pts:
            return Image.new("RGBA", (tw, th), fallback_rgba)

    # Fill any transparent pixel with nearest opaque pixel in the face (or fallback)
    for y in range(th):
        for x in range(tw):
            r, g, b, a = px[x, y]
            if a < 255:
                if a >= 128:
                    px[x, y] = (r, g, b, 255)
                elif opaque_pts:
                    nearest = min(
                        opaque_pts,
                        key=lambda pt: (pt[0] - x) * (pt[0] - x) + (pt[1] - y) * (pt[1] - y),
                    )
                    px[x, y] = (nearest[2][0], nearest[2][1], nearest[2][2], 255)
                else:
                    px[x, y] = fallback_rgba
    return resized


def _repack_box_uv_atlas(
    entity_id: str,
    ordered_bones: list[dict[str, Any]],
) -> tuple[dict[int, tuple[int, int]], int, int]:
    """Pack every cube's Java box-UV unfold into a clean non-overlapping power-of-two PNG atlas.

    Returns (uv_by_cube_id, atlas_w, atlas_h) and writes the repacked PNG to TEX_OUT_DIR.
    """
    src_path = TEX_SRC_DIR / f"{entity_id}.png"
    src_img = Image.open(src_path).convert("RGBA")
    entity_fallback = _dominant_opaque_color(src_img)

    # Collect every cube in deterministic order
    cubes: list[dict[str, Any]] = []
    for b in ordered_bones:
        for c in b.get("cubes", []):
            cubes.append(c)

    # Compute exact box-UV rectangle (box_w, box_h) for each cube
    items: list[tuple[int, int, int, int, int, int, dict[str, Any]]] = []
    for idx, c in enumerate(cubes):
        dx, dy, dz = _cube_box_dims(c)
        box_w = 2 * (dx + dz)
        box_h = dz + dy
        items.append((box_h, box_w, idx, dx, dy, dz, c))

    # Shelf-pack sorted by descending height, then descending width, with 1px padding
    pad = 1
    sorted_items = sorted(items, key=lambda it: (-it[0], -it[1], it[2]))
    candidates = [
        (64, 64),
        (128, 128),
        (256, 256),
        (512, 512),
        (1024, 1024),
    ]

    atlas_w = atlas_h = 0
    placements: dict[int, tuple[int, int, int, int, int]] = {}
    for cw, ch in candidates:
        cur_x = 0
        cur_y = 0
        shelf_h = 0
        ok = True
        trial: dict[int, tuple[int, int, int, int, int]] = {}
        for box_h, box_w, _idx, dx, dy, dz, c in sorted_items:
            if box_w > cw or box_h > ch:
                ok = False
                break
            if cur_x > 0 and cur_x + box_w > cw:
                cur_x = 0
                cur_y += shelf_h + pad
                shelf_h = 0
            if cur_y + box_h > ch:
                ok = False
                break
            trial[id(c)] = (cur_x, cur_y, dx, dy, dz)
            cur_x += box_w + pad
            shelf_h = max(shelf_h, box_h)
        if ok:
            atlas_w, atlas_h = cw, ch
            placements = trial
            break

    if not atlas_w:
        raise RuntimeError(f"Failed to pack Java box-UV atlas for {entity_id}")

    atlas = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    uv_map: dict[int, tuple[int, int]] = {}

    # Paint all 6 faces of every cube into its exact MC 1.21.4 ModelPart$Cuboid box-UV slots:
    #   up    (Java DOWN / y=minY / world top):    [u+dz,          v,    dx, dz]
    #   down  (Java UP   / y=maxY / world bottom): [u+dz+dx,       v,    dx, dz] (V-inverted in Cuboid)
    #   west  (Java WEST / x=minX / -X side):      [u,             v+dz, dz, dy]
    #   north (Java NORTH/ z=minZ / -Z front):     [u+dz,          v+dz, dx, dy]
    #   east  (Java EAST / x=maxX / +X side):      [u+dz+dx,       v+dz, dz, dy]
    #   south (Java SOUTH/ z=maxZ / +Z back):      [u+2*dz+dx,     v+dz, dx, dy]
    for c in cubes:
        u, v, dx, dy, dz = placements[id(c)]
        uv_map[id(c)] = (u, v)

        # Extract raw crops first so we can compute a cube-level opaque fallback if any single face is empty
        raw_crops: dict[str, Image.Image | None] = {}
        cube_rgb_sum = [0, 0, 0]
        cube_rgb_cnt = 0
        for fname in ("north", "south", "east", "west", "up", "down"):
            crop = _crop_bedrock_face(src_img, c, fname, dx, dy, dz)
            raw_crops[fname] = crop
            if crop is not None:
                cpx = crop.load()
                for cy in range(crop.height):
                    for cx in range(crop.width):
                        r, g, b, a = cpx[cx, cy]
                        if a >= 128:
                            cube_rgb_sum[0] += r
                            cube_rgb_sum[1] += g
                            cube_rgb_sum[2] += b
                            cube_rgb_cnt += 1

        cube_fallback = (
            (
                cube_rgb_sum[0] // cube_rgb_cnt,
                cube_rgb_sum[1] // cube_rgb_cnt,
                cube_rgb_sum[2] // cube_rgb_cnt,
                255,
            )
            if cube_rgb_cnt > 0
            else entity_fallback
        )

        face_slots = (
            ("up", u + dz, v, dx, dz, False),
            ("down", u + dz + dx, v, dx, dz, True),
            ("west", u, v + dz, dz, dy, False),
            ("north", u + dz, v + dz, dx, dy, False),
            ("east", u + dz + dx, v + dz, dz, dy, False),
            ("south", u + 2 * dz + dx, v + dz, dx, dy, False),
        )
        for fname, tx, ty, tw, th, flip_v in face_slots:
            painted = _ensure_opaque_face(raw_crops[fname], tw, th, cube_fallback)
            if flip_v:
                painted = painted.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            atlas.paste(painted, (tx, ty))

    TEX_OUT_DIR.mkdir(parents=True, exist_ok=True)
    atlas.save(TEX_OUT_DIR / f"{entity_id}.png", format="PNG")
    return uv_map, atlas_w, atlas_h


def _sanitize_java_id(name: str) -> str:
    out = "".join(ch if (ch.isalnum() or ch == "_") else "_" for ch in name)
    if out and out[0].isdigit():
        out = "b_" + out
    return out


def _bone_animation_code(entity_id: str, bone_names: set[str]) -> str:
    """Return tailored native Java 1.21.4 procedural animation code for each entity model."""
    if entity_id == "ancient_golem":
        return """        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // 360-degree spinning floating runestone halo + counter-spinning core
        this.orbitRing.yaw += t * 0.078F;
        this.orbitRing.pivotY += MathHelper.sin(t * 0.10F) * 1.6F;
        this.core.yaw -= t * 0.085F;
        this.core.pivotY += MathHelper.sin(t * 0.16F) * 1.0F;

        // Breathing & heavy titan stride (clamped so torso stays seated on hips with zero gap)
        this.body.pivotY += MathHelper.sin(t * 0.08F) * 0.35F;
        this.body.roll += MathHelper.sin(swing * 0.55F) * 0.035F * speed;
        this.leftLeg.pitch += MathHelper.cos(swing * 0.55F) * 0.45F * speed;
        this.rightLeg.pitch -= MathHelper.cos(swing * 0.55F) * 0.45F * speed;
        this.leftArm.pitch -= MathHelper.cos(swing * 0.55F) * 0.40F * speed;
        this.rightArm.pitch += MathHelper.cos(swing * 0.55F) * 0.35F * speed;

        // Head tracking
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.65F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.50F;

        // Massive seismic hammer slam
        if (atk > 0.0F) {
            float slam = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= slam * 2.15F;
            this.hammer.pitch += slam * 0.45F;
            this.body.pitch += slam * 0.22F;
        } else if (state.attacking) {
            this.rightArm.pitch -= 0.45F + MathHelper.sin(t * 0.25F) * 0.25F;
        }"""

    if entity_id == "ignis_overlord":
        return """        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // Draconic Balrog flapping wings
        float flap = MathHelper.sin(t * 0.15F) * 0.34F + (speed * 0.18F);
        this.leftWing.yaw -= flap;
        this.rightWing.yaw += flap;
        this.leftWing.roll -= flap * 0.35F;
        this.rightWing.roll += flap * 0.35F;

        // Articulated serpentine tail sway
        this.tail1.yaw += MathHelper.sin(t * 0.12F) * 0.24F;
        this.tail2.yaw += MathHelper.sin(t * 0.12F - 1.0F) * 0.34F;
        this.tail2.pitch += MathHelper.cos(t * 0.10F) * 0.10F;

        // Roaring jaw pulse & head tracking
        this.jaw.pitch += 0.10F + Math.abs(MathHelper.sin(t * 0.11F)) * 0.18F;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.65F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.50F;

        // Heavy demonic march
        this.leftLeg.pitch += MathHelper.cos(swing * 0.60F) * 0.52F * speed;
        this.rightLeg.pitch -= MathHelper.cos(swing * 0.60F) * 0.52F * speed;
        this.leftArm.pitch -= MathHelper.cos(swing * 0.60F) * 0.42F * speed;
        this.rightArm.pitch += MathHelper.cos(swing * 0.60F) * 0.35F * speed;

        // Magma greatsword cleave
        if (atk > 0.0F) {
            float cleave = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= cleave * 2.05F;
            this.magmaBlade.pitch += cleave * 0.40F;
            this.jaw.pitch += cleave * 0.35F;
        } else if (state.attacking) {
            this.rightArm.pitch -= 0.40F;
            this.jaw.pitch += 0.25F;
        }"""

    if entity_id == "shadow_queen":
        return """        float t = state.ageInTicks;
        float atk = state.handSwing;

        // Counter-rotating legless shadow vortex tornado
        this.vortex1.yaw += t * 0.095F;
        this.vortex2.yaw -= t * 0.165F;

        // Spectral levitation bob (move whole root so body & vortex stay locked together with zero gap)
        float hover = MathHelper.sin(t * 0.11F) * 1.9F;
        this.root.pivotY += hover;

        // 4 undulating phantom arms
        this.armL1.pitch += MathHelper.sin(t * 0.14F) * 0.22F;
        this.armR1.pitch -= MathHelper.sin(t * 0.14F) * 0.22F;
        this.armL2.pitch += MathHelper.cos(t * 0.16F) * 0.28F;
        this.armR2.pitch -= MathHelper.cos(t * 0.16F) * 0.28F;
        this.armL1.roll -= MathHelper.sin(t * 0.10F) * 0.12F;
        this.armR1.roll += MathHelper.sin(t * 0.10F) * 0.12F;

        // Floating phantom blade fans pulsing behind shoulders
        float fanPulse = MathHelper.sin(t * 0.13F) * 0.16F;
        this.bladeFanL.roll -= fanPulse;
        this.bladeFanR.roll += fanPulse;
        this.bladeFanL.yaw -= MathHelper.cos(t * 0.11F) * 0.14F;
        this.bladeFanR.yaw += MathHelper.cos(t * 0.11F) * 0.14F;

        // Head tracking
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.70F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.55F;

        // Spectral blade fan sweep on attack
        if (atk > 0.0F) {
            float sweep = MathHelper.sin(atk * (float) Math.PI);
            this.armL1.pitch -= sweep * 1.45F;
            this.armR1.pitch -= sweep * 1.45F;
            this.bladeFanL.yaw += sweep * 0.55F;
            this.bladeFanR.yaw -= sweep * 0.55F;
        } else if (state.attacking) {
            this.armL1.pitch -= 0.45F;
            this.armR1.pitch -= 0.45F;
        }"""

    if entity_id == "eclipse_archon":
        return """        float t = state.ageInTicks;
        float atk = state.handSwing;

        // Celestial floating hover
        this.core.pivotY += MathHelper.sin(t * 0.10F) * 2.2F;
        this.crown.pivotY += MathHelper.sin(t * 0.15F + 0.8F) * 1.1F;
        this.crown.yaw += MathHelper.sin(t * 0.06F) * 0.18F;

        // Counter-rotating Ophanim eye halos (outer vertical wheel + inner tilted gimbal)
        this.haloOuter.roll += t * 0.055F;
        this.haloInner.yaw -= t * 0.088F;
        this.haloInner.pitch += MathHelper.sin(t * 0.07F) * 0.20F;

        // 4 Seraphim X-wings beating in harmonic phase
        float flapTop = MathHelper.sin(t * 0.13F) * 0.30F;
        float flapBot = MathHelper.sin(t * 0.13F - 0.75F) * 0.26F;
        this.wingTL.yaw -= flapTop;
        this.wingTR.yaw += flapTop;
        this.wingTL.roll -= flapTop * 0.35F;
        this.wingTR.roll += flapTop * 0.35F;

        this.wingBL.yaw -= flapBot;
        this.wingBR.yaw += flapBot;
        this.wingBL.roll += flapBot * 0.30F;
        this.wingBR.roll -= flapBot * 0.30F;

        // Subtle gaze toward target
        this.core.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.35F;

        // Judgment surge when attacking
        if (atk > 0.0F || state.attacking) {
            float surge = atk > 0.0F ? MathHelper.sin(atk * (float) Math.PI) : 0.45F;
            this.wingTL.yaw += surge * 0.45F;
            this.wingTR.yaw -= surge * 0.45F;
            this.haloOuter.roll += surge * 0.65F;
        }"""

    if entity_id == "magma_crawler":
        return """        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // Authentic 6-leg alternating tripod arachnid gait
        float phaseA = MathHelper.sin(swing * 1.35F) * 0.42F * speed;
        float phaseB = -phaseA;
        float liftA = Math.abs(MathHelper.cos(swing * 1.35F)) * 0.22F * speed;
        float liftB = Math.abs(MathHelper.sin(swing * 1.35F)) * 0.22F * speed;

        this.legL1.yaw += phaseA;
        this.legL1.roll -= liftA;
        this.legR2.yaw -= phaseA;
        this.legR2.roll += liftA;
        this.legL3.yaw += phaseA;
        this.legL3.roll -= liftA;

        this.legR1.yaw -= phaseB;
        this.legR1.roll += liftB;
        this.legL2.yaw += phaseB;
        this.legL2.roll -= liftB;
        this.legR3.yaw -= phaseB;
        this.legR3.roll += liftB;

        // Pulsing magma abdomen & head tracking
        this.abdomen.pitch += MathHelper.sin(t * 0.16F) * 0.07F;
        this.abdomen.yaw += MathHelper.cos(swing * 0.9F) * 0.09F * speed;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.60F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.45F;

        // Snapping mandibles
        float snap = atk > 0.0F
            ? MathHelper.sin(atk * (float) Math.PI) * 0.55F
            : MathHelper.sin(t * 0.18F) * 0.12F;
        this.mandibleL.yaw -= snap;
        this.mandibleR.yaw += snap;"""

    if entity_id == "soul_reaper":
        return """        float t = state.ageInTicks;
        float atk = state.handSwing;

        // Spectral hovering & gliding sway
        this.body.pivotY += MathHelper.sin(t * 0.13F) * 1.8F;
        this.body.pitch += MathHelper.sin(t * 0.09F) * 0.07F;
        this.shroud.pitch += 0.10F + MathHelper.sin(t * 0.13F - 0.6F) * 0.12F;
        this.shroud.roll += MathHelper.cos(t * 0.10F) * 0.08F;

        // Reaping scythe posture
        this.rightArm.pitch -= 0.30F + MathHelper.sin(t * 0.12F) * 0.10F;
        this.leftArm.pitch -= 0.25F + MathHelper.cos(t * 0.12F) * 0.12F;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.75F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.55F;

        if (atk > 0.0F) {
            float slash = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= slash * 1.85F;
            this.rightArm.yaw -= slash * 0.45F;
            this.scythe.pitch += slash * 0.55F;
        } else if (state.attacking) {
            this.rightArm.pitch -= 0.55F;
        }"""

    if entity_id == "void_wraith":
        return """        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        // Eerie floating wraith motion (move whole root so legs stay joined to torso)
        this.root.pivotY += MathHelper.sin(t * 0.14F) * 1.2F - 1.2F;
        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.80F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.60F;
        this.rightLeg.pitch += MathHelper.cos(swing * 0.6662F) * 0.45F * speed + 0.15F;
        this.leftLeg.pitch -= MathHelper.cos(swing * 0.6662F) * 0.45F * speed - 0.15F;
        this.rightArm.pitch -= 0.55F + MathHelper.sin(t * 0.15F) * 0.15F;
        this.leftArm.pitch -= 0.55F - MathHelper.sin(t * 0.15F) * 0.15F;
        if (atk > 0.0F) {
            float slash = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= slash * 1.35F;
            this.leftArm.pitch -= slash * 1.15F;
        }"""

    # Standard humanoid / NPC animation
    is_npc = entity_id.startswith("npc_")
    if is_npc:
        return """        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;

        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.85F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.65F;
        this.rightLeg.pitch += MathHelper.cos(swing * 0.6662F) * 0.90F * speed;
        this.leftLeg.pitch -= MathHelper.cos(swing * 0.6662F) * 0.90F * speed;
        this.rightArm.pitch -= MathHelper.cos(swing * 0.6662F) * 0.65F * speed;
        this.leftArm.pitch += MathHelper.cos(swing * 0.6662F) * 0.65F * speed;
        this.rightArm.roll += MathHelper.sin(t * 0.067F) * 0.04F;
        this.leftArm.roll -= MathHelper.sin(t * 0.067F) * 0.04F;"""

    return """        float t = state.ageInTicks;
        float swing = state.limbSwing;
        float speed = state.limbSwingAmount;
        float atk = state.handSwing;

        this.head.yaw += state.headYaw * ((float) Math.PI / 180.0F) * 0.85F;
        this.head.pitch += state.headPitch * ((float) Math.PI / 180.0F) * 0.65F;
        this.rightLeg.pitch += MathHelper.cos(swing * 0.6662F) * 1.15F * speed;
        this.leftLeg.pitch -= MathHelper.cos(swing * 0.6662F) * 1.15F * speed;
        this.rightArm.pitch -= MathHelper.cos(swing * 0.6662F) * 0.90F * speed;
        this.leftArm.pitch += MathHelper.cos(swing * 0.6662F) * 0.90F * speed;
        this.rightArm.roll += MathHelper.sin(t * 0.09F) * 0.05F;
        this.leftArm.roll -= MathHelper.sin(t * 0.09F) * 0.05F;
        if (atk > 0.0F) {
            float slash = MathHelper.sin(atk * (float) Math.PI);
            this.rightArm.pitch -= slash * 1.65F;
        } else if (state.attacking) {
            this.rightArm.pitch -= 0.55F;
        }"""


def _cuboid_call(
    u: int,
    v: int,
    cx: float,
    cy: float,
    cz: float,
    sx: float,
    sy: float,
    sz: float,
    inflate: float,
) -> str:
    """Format `.uv(u, v).cuboid(...)` with exact integer UV sizes + Dilation for fractional Bedrock sizes."""
    dx = max(1, int(math.floor(sx + 1e-6)))
    dy = max(1, int(math.floor(sy + 1e-6)))
    dz = max(1, int(math.floor(sz + 1e-6)))
    ex = (sx - dx) * 0.5 + inflate
    ey = (sy - dy) * 0.5 + inflate
    ez = (sz - dz) * 0.5 + inflate
    jx = cx + (sx - dx) * 0.5
    jy = cy + (sy - dy) * 0.5
    jz = cz + (sz - dz) * 0.5
    base = (
        f".uv({u}, {v}).cuboid("
        f"{_fmt_f(jx)}, {_fmt_f(jy)}, {_fmt_f(jz)}, "
        f"{_fmt_f(float(dx))}, {_fmt_f(float(dy))}, {_fmt_f(float(dz))}"
    )
    if abs(ex) < 1e-6 and abs(ey) < 1e-6 and abs(ez) < 1e-6:
        return base + ")"
    if abs(ex - ey) < 1e-6 and abs(ey - ez) < 1e-6:
        return base + f", new Dilation({_fmt_f(ex)}))"
    return base + f", new Dilation({_fmt_f(ex)}, {_fmt_f(ey)}, {_fmt_f(ez)}))"


def generate_model_class(ent: dict[str, Any]) -> tuple[str, int, int, int, int]:
    """Generate a native Minecraft 1.21.4 EntityModel class & repacked Java box-UV PNG atlas."""
    geo_path = GEO_DIR / f"{ent['id']}.geo.json"
    data = json.loads(geo_path.read_text(encoding="utf-8"))
    geo = data["minecraft:geometry"][0]
    bones: list[dict[str, Any]] = geo["bones"]

    bones_by_name = {b["name"]: b for b in bones}
    bone_names = set(bones_by_name.keys())
    model_class = ent["model_class"]

    # Determine which bones need fields in the model class (all top-level & animated bones)
    # To guarantee every parent chain works cleanly, store fields for every bone in the geo file.
    ordered_bones: list[dict[str, Any]] = []
    visited: set[str] = set()

    def visit(bname: str) -> None:
        if bname in visited:
            return
        b = bones_by_name[bname]
        parent = b.get("parent")
        if parent and parent in bones_by_name:
            visit(parent)
        visited.add(bname)
        ordered_bones.append(b)

    for b in bones:
        visit(b["name"])

    # Repack Bedrock per-face PNG into a clean, non-overlapping Java box-UV atlas PNG
    uv_map, tex_w, tex_h = _repack_box_uv_atlas(ent["id"], ordered_bones)

    total_cubes = 0
    builder_lines: list[str] = []
    field_decls: list[str] = []
    ctor_assigns: list[str] = []

    for b in ordered_bones:
        bname = b["name"]
        jname = _sanitize_java_id(bname)
        parent = b.get("parent")
        bp = b.get("pivot", [0.0, 0.0, 0.0])
        brot = b.get("rotation") or [0.0, 0.0, 0.0]

        field_decls.append(f"    private final ModelPart {jname};")

        if parent is None:
            parent_var = "modelPartData"
            ctor_assigns.append(f'        this.{jname} = root.getChild("{bname}");')
            rel_x = float(bp[0])
            rel_y = 24.0 - float(bp[1])
            rel_z = float(bp[2])
        else:
            parent_j = _sanitize_java_id(parent)
            parent_var = f"{parent_j}Data"
            ctor_assigns.append(f'        this.{jname} = this.{parent_j}.getChild("{bname}");')
            pp = bones_by_name[parent].get("pivot", [0.0, 0.0, 0.0])
            rel_x = float(bp[0]) - float(pp[0])
            rel_y = -(float(bp[1]) - float(pp[1]))
            rel_z = float(bp[2]) - float(pp[2])

        # Exact Y-reflection conjugation of right-handed X->Y->Z rotation:
        # S * (Rz(rz) Ry(ry) Rx(rx)) * S = Rz(-rz) Ry(+ry) Rx(-rx)
        pitch = -math.radians(float(brot[0]))
        yaw = math.radians(float(brot[1]))
        roll = -math.radians(float(brot[2]))

        if abs(pitch) < 1e-6 and abs(yaw) < 1e-6 and abs(roll) < 1e-6:
            transform_expr = f"ModelTransform.pivot({_fmt_f(rel_x)}, {_fmt_f(rel_y)}, {_fmt_f(rel_z)})"
        else:
            transform_expr = (
                f"ModelTransform.of({_fmt_f(rel_x)}, {_fmt_f(rel_y)}, {_fmt_f(rel_z)}, "
                f"{_fmt_f(pitch)}, {_fmt_f(yaw)}, {_fmt_f(roll)})"
            )

        cubes = b.get("cubes", [])
        plain_cubes: list[dict[str, Any]] = []
        rot_cubes: list[tuple[int, dict[str, Any]]] = []
        for idx, c in enumerate(cubes):
            total_cubes += 1
            crot = c.get("rotation")
            if crot and any(abs(float(a)) > 1e-5 for a in crot):
                rot_cubes.append((idx, c))
            else:
                plain_cubes.append(c)

        builder_var = f"{jname}Data"
        if plain_cubes:
            builder_lines.append(f"        ModelPartBuilder {jname}Builder = ModelPartBuilder.create();")
            for c in plain_cubes:
                ox, oy, oz = [float(x) for x in c["origin"]]
                sx, sy, sz = [float(x) for x in c["size"]]
                u, v = uv_map[id(c)]
                cx = ox - float(bp[0])
                cy = float(bp[1]) - (oy + sy)
                cz = oz - float(bp[2])
                inflate = float(c.get("inflate", 0.0))
                builder_lines.append(
                    f"        {jname}Builder{_cuboid_call(u, v, cx, cy, cz, sx, sy, sz, inflate)};"
                )
            builder_lines.append(
                f'        ModelPartData {builder_var} = {parent_var}.addChild("{bname}", {jname}Builder, {transform_expr});'
            )
        else:
            builder_lines.append(
                f'        ModelPartData {builder_var} = {parent_var}.addChild("{bname}", ModelPartBuilder.create(), {transform_expr});'
            )

        # Rotated sub-cubes become child ModelPartData nodes preserving exact pivot & rotation
        for idx, c in rot_cubes:
            ox, oy, oz = [float(x) for x in c["origin"]]
            sx, sy, sz = [float(x) for x in c["size"]]
            cp = [float(x) for x in c.get("pivot", bp)]
            crot = [float(x) for x in c["rotation"]]
            u, v = uv_map[id(c)]
            crx = cp[0] - float(bp[0])
            cry = -(cp[1] - float(bp[1]))
            crz = cp[2] - float(bp[2])
            cpitch = -math.radians(crot[0])
            cyaw = math.radians(crot[1])
            croll = -math.radians(crot[2])
            cx = ox - cp[0]
            cy = cp[1] - (oy + sy)
            cz = oz - cp[2]
            inflate = float(c.get("inflate", 0.0))
            sub_name = f"{bname}_c{idx}"
            builder_lines.append(
                f'        {builder_var}.addChild("{sub_name}", '
                f"ModelPartBuilder.create(){_cuboid_call(u, v, cx, cy, cz, sx, sy, sz, inflate)}, "
                f"ModelTransform.of({_fmt_f(crx)}, {_fmt_f(cry)}, {_fmt_f(crz)}, "
                f"{_fmt_f(cpitch)}, {_fmt_f(cyaw)}, {_fmt_f(croll)}));"
            )

    anim_body = _bone_animation_code(ent["id"], bone_names)

    src = f"""package com.aetheria.client.render.model;

import com.aetheria.client.render.AetheriaEntityRenderState;
import net.minecraft.client.model.Dilation;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.entity.model.EntityModel;
import net.minecraft.util.math.MathHelper;

/**
 * Native Minecraft Java Edition 1.21.4 EntityModel converted from
 * AetheriaRPG_RP/models/entity/{ent['id']}.geo.json ({len(ordered_bones)} bones, {total_cubes} cubes, {tex_w}x{tex_h} box-UV atlas).
 */
public class {model_class} extends EntityModel<AetheriaEntityRenderState> {{
{chr(10).join(field_decls)}

    public {model_class}(ModelPart root) {{
        super(root);
{chr(10).join(ctor_assigns)}
    }}

    public static TexturedModelData getTexturedModelData() {{
        ModelData modelData = new ModelData();
        ModelPartData modelPartData = modelData.getRoot();

{chr(10).join(builder_lines)}

        return TexturedModelData.of(modelData, {tex_w}, {tex_h});
    }}

    @Override
    public void setAngles(AetheriaEntityRenderState state) {{
        super.setAngles(state);
{anim_body}
    }}
}}
"""
    return src, len(ordered_bones), total_cubes, tex_w, tex_h


def generate_render_infra() -> dict[Path, str]:
    files: dict[Path, str] = {}

    files[RENDER_DIR / "AetheriaEntityRenderState.java"] = """package com.aetheria.client.render;

import net.minecraft.client.render.entity.state.LivingEntityRenderState;

/**
 * Shared render state for all 15 Aetheria RPG native 3D entity models (MC 1.21.4).
 */
public class AetheriaEntityRenderState extends LivingEntityRenderState {
    public float ageInTicks;
    public float limbSwing;
    public float limbSwingAmount;
    public boolean attacking;
    public float handSwing;
    public float headYaw;
    public float headPitch;
}
"""

    files[RENDER_DIR / "AetheriaMobRenderer.java"] = """package com.aetheria.client.render;

import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.model.EntityModel;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;

/**
 * Native Minecraft 1.21.4 MobEntityRenderer for Aetheria RPG entities and bosses.
 */
public class AetheriaMobRenderer<T extends MobEntity, M extends EntityModel<AetheriaEntityRenderState>>
        extends MobEntityRenderer<T, AetheriaEntityRenderState, M> {

    private final Identifier texture;

    public AetheriaMobRenderer(EntityRendererFactory.Context context, M model, float shadowRadius, Identifier texture) {
        super(context, model, shadowRadius);
        this.texture = texture;
    }

    @Override
    public AetheriaEntityRenderState createRenderState() {
        return new AetheriaEntityRenderState();
    }

    @Override
    public void updateRenderState(T entity, AetheriaEntityRenderState state, float tickDelta) {
        super.updateRenderState(entity, state, tickDelta);
        state.ageInTicks = entity.age + tickDelta;
        state.limbSwing = entity.limbAnimator.getPos(tickDelta);
        state.limbSwingAmount = entity.limbAnimator.getSpeed(tickDelta);
        state.attacking = entity.isAttacking() || entity.handSwinging;
        state.handSwing = entity.getHandSwingProgress(tickDelta);
        float bodyYaw = MathHelper.lerpAngleDegrees(tickDelta, entity.prevBodyYaw, entity.bodyYaw);
        float headYaw = MathHelper.lerpAngleDegrees(tickDelta, entity.prevHeadYaw, entity.headYaw);
        state.headYaw = MathHelper.wrapDegrees(headYaw - bodyYaw);
        state.headPitch = MathHelper.lerp(tickDelta, entity.prevPitch, entity.getPitch());
    }

    @Override
    public Identifier getTexture(AetheriaEntityRenderState state) {
        return this.texture;
    }
}
"""

    layer_decls = []
    model_imports = []
    reg_lines = []
    for ent in ENTITIES:
        mc = ent["model_class"]
        const = ent["const"]
        eid = ent["id"]
        shadow = _fmt_f(ent["shadow"])
        model_imports.append(f"import com.aetheria.client.render.model.{mc};")
        layer_decls.append(
            f'    public static final EntityModelLayer {const}_LAYER = '
            f'new EntityModelLayer(Identifier.of("aetheria", "{eid}"), "main");'
        )
        reg_lines.append(
            f"        EntityModelLayerRegistry.registerModelLayer({const}_LAYER, {mc}::getTexturedModelData);"
        )
        reg_lines.append(
            f"        EntityRendererRegistry.register(ModEntities.{const}, ctx -> new AetheriaMobRenderer<>("
            f'ctx, new {mc}(ctx.getPart({const}_LAYER)), {shadow}, '
            f'Identifier.of("aetheria", "textures/entity/{eid}.png")));'
        )

    files[RENDER_DIR / "ModEntityRenderers.java"] = f"""package com.aetheria.client.render;

{chr(10).join(model_imports)}
import com.aetheria.entity.ModEntities;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.util.Identifier;

/**
 * Registers all 15 native Minecraft 1.21.4 EntityModelLayers and MobEntityRenderers for Aetheria RPG.
 */
public final class ModEntityRenderers {{
{chr(10).join(layer_decls)}

    private ModEntityRenderers() {{
    }}

    public static void registerClient() {{
{chr(10).join(reg_lines)}
    }}
}}
"""
    return files


def generate_entity_classes() -> dict[Path, str]:
    files: dict[Path, str] = {}

    # 1. Abstract AetheriaBossEntity
    files[ENTITY_DIR / "AetheriaBossEntity.java"] = """package com.aetheria.entity;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.boss.ServerBossBar;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.registry.Registries;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Base class for all 4 monumental Aetheria RPG 3D bosses:
 * provides ServerBossBar tracking, telegraphed 2-skill special-power state machine,
 * particle/sound helpers, and safe mythic loot drops via Registries.ITEM.
 */
public abstract class AetheriaBossEntity extends HostileEntity {
    protected final ServerBossBar bossBar;
    protected int powerCooldownTicks = 90;
    protected int pendingTelegraphTicks = 0;
    protected int pendingPowerIndex = -1;
    protected int nextSkillToggle = 0;
    protected final List<Vec3d> markedPositions = new ArrayList<>();
    protected double aimedAngle = 0.0;

    protected AetheriaBossEntity(EntityType<? extends HostileEntity> entityType, World world,
                                 Text bossTitle, BossBar.Color barColor) {
        super(entityType, world);
        this.bossBar = new ServerBossBar(bossTitle, barColor, BossBar.Style.NOTCHED_10);
        this.experiencePoints = 120;
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.05, true));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.8));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 24.0F));
        this.goalSelector.add(7, new LookAroundGoal(this));

        this.targetSelector.add(1, new RevengeGoal(this));
        this.targetSelector.add(2, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override
    public boolean cannotDespawn() {
        return true;
    }

    @Override
    public void onStartedTrackingBy(ServerPlayerEntity player) {
        super.onStartedTrackingBy(player);
        this.bossBar.addPlayer(player);
    }

    @Override
    public void onStoppedTrackingBy(ServerPlayerEntity player) {
        super.onStoppedTrackingBy(player);
        this.bossBar.removePlayer(player);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld() instanceof ServerWorld serverWorld) {
            this.bossBar.setPercent(Math.max(0.0F, Math.min(1.0F, this.getHealth() / this.getMaxHealth())));
            if (this.isAlive()) {
                this.tickBossSpecialPowers(serverWorld);
            }
        }
    }

    private void tickBossSpecialPowers(ServerWorld world) {
        if (this.pendingTelegraphTicks > 0) {
            this.pendingTelegraphTicks--;
            this.tickTelegraphVisuals(world, this.pendingPowerIndex, this.pendingTelegraphTicks);
            if (this.pendingTelegraphTicks == 0) {
                int idx = this.pendingPowerIndex;
                this.pendingPowerIndex = -1;
                this.executeSpecialPower(world, idx);
                this.markedPositions.clear();
            }
            return;
        }

        if (this.powerCooldownTicks > 0) {
            this.powerCooldownTicks--;
            return;
        }

        List<ServerPlayerEntity> nearby = this.getNearbyPlayers(world, 22.0);
        if (nearby.isEmpty()) {
            this.powerCooldownTicks = 30;
            return;
        }

        int powerIndex = this.nextSkillToggle % 2;
        this.nextSkillToggle++;
        int telegraphTicks = this.beginTelegraphPower(world, powerIndex, nearby);
        if (telegraphTicks > 0) {
            this.pendingPowerIndex = powerIndex;
            this.pendingTelegraphTicks = telegraphTicks;
            this.powerCooldownTicks = this.getPowerCooldown(powerIndex);
        } else {
            this.powerCooldownTicks = 60;
        }
    }

    protected abstract int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby);

    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
    }

    protected abstract void executeSpecialPower(ServerWorld world, int powerIndex);

    protected int getPowerCooldown(int powerIndex) {
        return powerIndex == 0 ? 150 : 165;
    }

    protected abstract void dropBossLoot(ServerWorld world);

    @Override
    public void onDeath(DamageSource damageSource) {
        super.onDeath(damageSource);
        if (this.getWorld() instanceof ServerWorld serverWorld) {
            this.bossBar.clearPlayers();
            this.dropBossLoot(serverWorld);
        }
    }

    protected List<ServerPlayerEntity> getNearbyPlayers(ServerWorld world, double radius) {
        Box box = this.getBoundingBox().expand(radius);
        List<ServerPlayerEntity> result = new ArrayList<>();
        for (ServerPlayerEntity p : world.getEntitiesByClass(ServerPlayerEntity.class, box,
                player -> player.isAlive() && !player.isSpectator() && !player.isCreative())) {
            if (p.squaredDistanceTo(this) <= radius * radius) {
                result.add(p);
            }
        }
        return result;
    }

    protected void warnNearbyPlayers(List<ServerPlayerEntity> players, String chatText, String actionBarText) {
        Text chat = Text.literal(chatText);
        Text bar = Text.literal(actionBarText);
        for (ServerPlayerEntity p : players) {
            p.sendMessage(chat, false);
            p.sendMessage(bar, true);
        }
    }

    protected void playBossSound(ServerWorld world, SoundEvent sound, float volume, float pitch) {
        world.playSound(null, this.getX(), this.getY(), this.getZ(), sound, SoundCategory.HOSTILE, volume, pitch);
    }

    protected void spawnParticleRing(ServerWorld world, Vec3d center, double radius, int count,
                                     ParticleEffect particle, double yOffset) {
        for (int i = 0; i < count; i++) {
            double angle = (i / (double) count) * Math.PI * 2.0;
            double px = center.x + Math.cos(angle) * radius;
            double py = center.y + yOffset;
            double pz = center.z + Math.sin(angle) * radius;
            world.spawnParticles(particle, px, py, pz, 1, 0.05, 0.05, 0.05, 0.01);
        }
    }

    protected void spawnParticlePillar(ServerWorld world, Vec3d base, double height, int steps,
                                       ParticleEffect particle) {
        for (int i = 0; i <= steps; i++) {
            double y = base.y + (height * i / (double) steps);
            world.spawnParticles(particle, base.x, y, base.z, 3, 0.25, 0.1, 0.25, 0.02);
        }
    }

    protected void applyRadialKnockback(LivingEntity target, Vec3d origin, double horizontal, double vertical) {
        double dx = target.getX() - origin.x;
        double dz = target.getZ() - origin.z;
        double len = Math.max(0.01, Math.hypot(dx, dz));
        target.addVelocity((dx / len) * horizontal, vertical, (dz / len) * horizontal);
        target.velocityModified = true;
    }

    protected void dropCustomItem(ServerWorld world, String itemPath, int count) {
        Item item = Registries.ITEM.get(Identifier.of("aetheria", itemPath));
        if (item != Items.AIR && count > 0) {
            this.dropStack(world, new ItemStack(item, count));
        }
    }
}
"""

    # 2. AncientGolemEntity (450 HP)
    files[ENTITY_DIR / "AncientGolemEntity.java"] = """package com.aetheria.entity;

import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Golem Ancestral — Colosso Rúnico (450 HP, 36-cube 3D boss).
 * Special powers: Seismic Slam & Runic Barrier.
 */
public class AncientGolemEntity extends AetheriaBossEntity {
    public AncientGolemEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§6Golem Ancestral §7— Colosso Rúnico"), BossBar.Color.YELLOW);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 450.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.22)
                .add(EntityAttributes.ATTACK_DAMAGE, 13.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.90)
                .add(EntityAttributes.ARMOR, 10.0)
                .add(EntityAttributes.FOLLOW_RANGE, 36.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            this.warnNearbyPlayers(nearby,
                    "§6⚠ [Golem Ancestral] §eErgue o Martelo Sísmico! Afaste-se!",
                    "§6⚠ MARTELO SÍSMICO — AFASTE-SE!");
            this.spawnParticleRing(world, pos, 8.5, 28, ParticleTypes.CRIT, 0.5);
            this.playBossSound(world, SoundEvents.ENTITY_IRON_GOLEM_ATTACK, 1.3F, 0.70F);
            return 30;
        } else {
            this.warnNearbyPlayers(nearby,
                    "§6⚠ [Golem Ancestral] §bAtiva Barreira Rúnica!",
                    "§b⚠ BARREIRA RÚNICA!");
            this.spawnParticleRing(world, pos, 6.0, 24, ParticleTypes.END_ROD, 1.2);
            this.playBossSound(world, SoundEvents.BLOCK_BEACON_ACTIVATE, 1.2F, 1.10F);
            return 22;
        }
    }

    @Override
    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
        if (ticksRemaining % 6 == 0) {
            if (powerIndex == 0) {
                this.spawnParticleRing(world, this.getPos(), 8.5, 16, ParticleTypes.CRIT, 0.35);
            } else {
                this.spawnParticleRing(world, this.getPos(), 5.5, 14, ParticleTypes.END_ROD, 1.2);
            }
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            // Seismic Slam
            this.spawnParticleRing(world, pos, 8.5, 32, ParticleTypes.EXPLOSION, 0.5);
            this.spawnParticleRing(world, pos, 5.0, 20, ParticleTypes.CAMPFIRE_COSY_SMOKE, 0.4);
            this.playBossSound(world, SoundEvents.ENTITY_DRAGON_FIREBALL_EXPLODE, 1.2F, 0.75F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 9.0)) {
                p.damage(world, this.getDamageSources().mobAttack(this), 11.0F);
                this.applyRadialKnockback(p, pos, 1.45, 0.55);
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 80, 1));
            }
        } else {
            // Runic Barrier
            this.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 100, 2));
            this.spawnParticleRing(world, pos, 6.8, 28, ParticleTypes.END_ROD, 1.2);
            this.playBossSound(world, SoundEvents.ENTITY_EVOKER_CAST_SPELL, 1.2F, 0.90F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 7.2)) {
                p.damage(world, this.getDamageSources().magic(), 6.0F);
                this.applyRadialKnockback(p, pos, 1.60, 0.45);
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "runic_hammer", 1);
        this.dropCustomItem(world, "mithril_ingot", 6);
        this.dropCustomItem(world, "ambar", 6);
        this.dropCustomItem(world, "runestone_block", 8);
    }
}
"""

    # 3. IgnisOverlordEntity (650 HP)
    files[ENTITY_DIR / "IgnisOverlordEntity.java"] = """package com.aetheria.entity;

import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Ignaroth, Senhor de Umbra Pyra (650 HP, 37-cube draconic Balrog boss).
 * Special powers: Magma Nova & Ash Pull / Meteor Volley.
 */
public class IgnisOverlordEntity extends AetheriaBossEntity {
    public IgnisOverlordEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§cIgnaroth §6— Senhor de Umbra Pyra"), BossBar.Color.RED);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 650.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.26)
                .add(EntityAttributes.ATTACK_DAMAGE, 17.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.92)
                .add(EntityAttributes.ARMOR, 12.0)
                .add(EntityAttributes.FOLLOW_RANGE, 40.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            this.warnNearbyPlayers(nearby,
                    "§c⚠ [Ignaroth] §6Carregando Nova de Magma!",
                    "§c⚠ NOVA DE MAGMA — RECUE!");
            this.spawnParticleRing(world, pos, 11.0, 32, ParticleTypes.FLAME, 0.7);
            this.playBossSound(world, SoundEvents.ENTITY_BLAZE_SHOOT, 1.3F, 0.65F);
            return 30;
        } else {
            this.markedPositions.clear();
            this.warnNearbyPlayers(nearby,
                    "§c⚠ [Ignaroth] §ePuxão das Cinzas & Chuva de Meteoros!",
                    "§6⚠ CHUVA DE METEOROS — MOVA-SE!");
            for (ServerPlayerEntity p : nearby) {
                this.markedPositions.add(p.getPos());
                this.spawnParticleRing(world, p.getPos(), 2.8, 14, ParticleTypes.LAVA, 0.6);
                // Ash pull slightly toward boss
                Vec3d pull = pos.subtract(p.getPos());
                double len = Math.max(0.01, Math.hypot(pull.x, pull.z));
                p.addVelocity((pull.x / len) * 0.55, 0.20, (pull.z / len) * 0.55);
                p.velocityModified = true;
            }
            this.playBossSound(world, SoundEvents.ENTITY_GHAST_WARN, 1.3F, 0.75F);
            return 30;
        }
    }

    @Override
    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
        if (ticksRemaining % 6 == 0) {
            if (powerIndex == 0) {
                this.spawnParticleRing(world, this.getPos(), 11.0, 18, ParticleTypes.FLAME, 0.6);
            } else {
                for (Vec3d mark : this.markedPositions) {
                    this.spawnParticleRing(world, mark, 2.8, 10, ParticleTypes.FLAME, 0.3);
                }
            }
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            // Magma Nova
            this.spawnParticleRing(world, pos, 6.0, 22, ParticleTypes.LAVA, 0.8);
            this.spawnParticleRing(world, pos, 11.5, 36, ParticleTypes.FLAME, 0.8);
            world.spawnParticles(ParticleTypes.EXPLOSION_EMITTER, pos.x, pos.y + 1.0, pos.z, 2, 1.0, 0.5, 1.0, 0.0);
            this.playBossSound(world, SoundEvents.ENTITY_DRAGON_FIREBALL_EXPLODE, 1.4F, 0.70F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 12.0)) {
                p.damage(world, this.getDamageSources().onFire(), 12.0F);
                p.setOnFireFor(6.0F);
                this.applyRadialKnockback(p, pos, 1.35, 0.50);
            }
        } else {
            // Meteor Volley
            this.playBossSound(world, SoundEvents.ENTITY_WITHER_BREAK_BLOCK, 1.3F, 0.80F);
            List<ServerPlayerEntity> nearby = this.getNearbyPlayers(world, 24.0);
            for (Vec3d mark : this.markedPositions) {
                this.spawnParticlePillar(world, mark, 8.0, 10, ParticleTypes.FLAME);
                world.spawnParticles(ParticleTypes.EXPLOSION, mark.x, mark.y + 0.5, mark.z, 4, 1.2, 0.4, 1.2, 0.05);
                world.spawnParticles(ParticleTypes.LAVA, mark.x, mark.y + 0.6, mark.z, 12, 1.4, 0.5, 1.4, 0.1);
                for (ServerPlayerEntity p : nearby) {
                    if (p.getPos().squaredDistanceTo(mark) <= 3.6 * 3.6) {
                        p.damage(world, this.getDamageSources().onFire(), 10.0F);
                        p.setOnFireFor(4.0F);
                        this.applyRadialKnockback(p, mark, 0.90, 0.40);
                    }
                }
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "ignis_greatsword", 1);
        this.dropCustomItem(world, "ignis_ingot", 8);
        this.dropCustomItem(world, "ignis_shard", 10);
        this.dropCustomItem(world, "adamantita_ingot", 4);
    }
}
"""

    # 4. ShadowQueenEntity (580 HP)
    files[ENTITY_DIR / "ShadowQueenEntity.java"] = """package com.aetheria.entity;

import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Rainha Sombria — Soberana do Vórtice (580 HP, 34-cube legless phantom boss).
 * Special powers: Void Blink & Phantom Blade Fan.
 */
public class ShadowQueenEntity extends AetheriaBossEntity {
    public ShadowQueenEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§5Rainha Sombria §d— Soberana do Vórtice"), BossBar.Color.PURPLE);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 580.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.30)
                .add(EntityAttributes.ATTACK_DAMAGE, 16.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.88)
                .add(EntityAttributes.ARMOR, 8.0)
                .add(EntityAttributes.FOLLOW_RANGE, 40.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        ServerPlayerEntity target = nearby.get(0);
        if (powerIndex == 0) {
            this.markedPositions.clear();
            // Mark spot slightly behind target
            Vec3d look = target.getRotationVec(1.0F);
            Vec3d blinkDest = target.getPos().subtract(look.x * 2.2, 0.0, look.z * 2.2);
            this.markedPositions.add(blinkDest);
            this.warnNearbyPlayers(nearby,
                    "§5⚠ [Rainha Sombria] §dDesaparece no Vórtice...",
                    "§5⚠ SALTO DO VAZIO!");
            this.spawnParticleRing(world, pos, 3.0, 18, ParticleTypes.DRAGON_BREATH, 1.0);
            this.spawnParticleRing(world, target.getPos(), 2.6, 16, ParticleTypes.PORTAL, 0.7);
            this.playBossSound(world, SoundEvents.ENTITY_ENDERMAN_TELEPORT, 1.2F, 0.80F);
            return 24;
        } else {
            this.aimedAngle = Math.atan2(target.getZ() - pos.z, target.getX() - pos.x);
            this.warnNearbyPlayers(nearby,
                    "§5⚠ [Rainha Sombria] §dAbre o Leque de Lâminas Espectrais!",
                    "§d⚠ LEQUE DE LÂMINAS — DESVIE!");
            for (int k = -2; k <= 2; k++) {
                double a = this.aimedAngle + k * 0.24;
                for (int r = 2; r <= 10; r += 2) {
                    world.spawnParticles(ParticleTypes.END_ROD,
                            pos.x + Math.cos(a) * r, pos.y + 1.4, pos.z + Math.sin(a) * r,
                            1, 0.05, 0.05, 0.05, 0.01);
                }
            }
            this.playBossSound(world, SoundEvents.ENTITY_VEX_CHARGE, 1.2F, 0.90F);
            return 28;
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        if (powerIndex == 0) {
            // Void Blink
            Vec3d dest = this.markedPositions.isEmpty() ? this.getPos() : this.markedPositions.get(0);
            this.requestTeleport(dest.x, dest.y, dest.z);
            this.spawnParticleRing(world, dest, 3.5, 24, ParticleTypes.DRAGON_BREATH, 1.0);
            this.playBossSound(world, SoundEvents.ENTITY_ENDERMAN_TELEPORT, 1.3F, 0.65F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 5.2)) {
                p.damage(world, this.getDamageSources().magic(), 10.0F);
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.BLINDNESS, 70, 0));
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 80, 1));
            }
        } else {
            // Phantom Blade Fan
            Vec3d pos = this.getPos();
            this.playBossSound(world, SoundEvents.ENTITY_WITHER_SHOOT, 1.2F, 1.20F);
            for (int k = -2; k <= 2; k++) {
                double a = this.aimedAngle + k * 0.24;
                for (int r = 2; r <= 11; r += 2) {
                    world.spawnParticles(ParticleTypes.SWEEP_ATTACK,
                            pos.x + Math.cos(a) * r, pos.y + 1.3, pos.z + Math.sin(a) * r,
                            1, 0.1, 0.1, 0.1, 0.0);
                    world.spawnParticles(ParticleTypes.WITCH,
                            pos.x + Math.cos(a) * r, pos.y + 1.3, pos.z + Math.sin(a) * r,
                            3, 0.2, 0.2, 0.2, 0.03);
                }
            }
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 11.5)) {
                double pAngle = Math.atan2(p.getZ() - pos.z, p.getX() - pos.x);
                double diff = Math.abs(Math.atan2(Math.sin(pAngle - this.aimedAngle), Math.cos(pAngle - this.aimedAngle)));
                if (diff <= 0.65) {
                    p.damage(world, this.getDamageSources().magic(), 12.0F);
                    p.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 80, 0));
                    this.applyRadialKnockback(p, pos, 1.15, 0.35);
                }
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "runeblade", 1);
        this.dropCustomItem(world, "aether_wings_chestplate", 1);
        this.dropCustomItem(world, "mithril_ingot", 6);
        this.dropCustomItem(world, "aether_essence", 8);
    }
}
"""

    # 5. EclipseArchonEntity (820 HP)
    files[ENTITY_DIR / "EclipseArchonEntity.java"] = """package com.aetheria.entity;

import java.util.List;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/**
 * Arconte do Eclipse — Divindade Ophanim (820 HP, 36-cube celestial deity boss).
 * Special powers: Gravity Well & Eclipse Judgment.
 */
public class EclipseArchonEntity extends AetheriaBossEntity {
    public EclipseArchonEntity(EntityType<? extends HostileEntity> entityType, World world) {
        super(entityType, world, Text.literal("§bArconte do Eclipse §e— Divindade Ophanim"), BossBar.Color.BLUE);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, 820.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.32)
                .add(EntityAttributes.ATTACK_DAMAGE, 19.0)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 0.95)
                .add(EntityAttributes.ARMOR, 14.0)
                .add(EntityAttributes.FOLLOW_RANGE, 44.0);
    }

    @Override
    protected int beginTelegraphPower(ServerWorld world, int powerIndex, List<ServerPlayerEntity> nearby) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            this.warnNearbyPlayers(nearby,
                    "§b⚠ [Arconte do Eclipse] §dPoço Gravitacional — Singularidade!",
                    "§d⚠ POÇO GRAVITACIONAL!");
            this.spawnParticleRing(world, pos, 13.0, 32, ParticleTypes.END_ROD, 1.5);
            this.playBossSound(world, SoundEvents.BLOCK_BEACON_AMBIENT, 1.3F, 0.70F);
            return 28;
        } else {
            this.markedPositions.clear();
            this.warnNearbyPlayers(nearby,
                    "§b⚠ [Arconte do Eclipse] §eJulgamento do Eclipse — Saia da marca!",
                    "§e⚠ JULGAMENTO DO ECLIPSE — MOVA-SE!");
            for (ServerPlayerEntity p : nearby) {
                Vec3d mark = p.getPos();
                this.markedPositions.add(mark);
                this.spawnParticleRing(world, mark, 3.8, 18, ParticleTypes.END_ROD, 0.3);
            }
            this.playBossSound(world, SoundEvents.ENTITY_LIGHTNING_BOLT_THUNDER, 1.2F, 1.15F);
            return 34;
        }
    }

    @Override
    protected void tickTelegraphVisuals(ServerWorld world, int powerIndex, int ticksRemaining) {
        if (powerIndex == 0 && ticksRemaining % 5 == 0) {
            Vec3d pos = this.getPos();
            double ringR = Math.max(2.5, (ticksRemaining / 28.0) * 12.0);
            this.spawnParticleRing(world, pos, ringR, 18, ParticleTypes.REVERSE_PORTAL, 1.2);
            // Continuous gravitational pull toward singularity core
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 13.5)) {
                Vec3d pull = pos.subtract(p.getPos());
                double len = Math.max(0.01, Math.hypot(pull.x, pull.z));
                p.addVelocity((pull.x / len) * 0.28, 0.04, (pull.z / len) * 0.28);
                p.velocityModified = true;
            }
        } else if (powerIndex == 1 && ticksRemaining % 6 == 0) {
            for (Vec3d mark : this.markedPositions) {
                this.spawnParticleRing(world, mark, 3.8, 12, ParticleTypes.ELECTRIC_SPARK, 0.25);
            }
        }
    }

    @Override
    protected void executeSpecialPower(ServerWorld world, int powerIndex) {
        Vec3d pos = this.getPos();
        if (powerIndex == 0) {
            // Singularity Outward Blast
            this.spawnParticleRing(world, pos, 9.5, 36, ParticleTypes.END_ROD, 1.3);
            world.spawnParticles(ParticleTypes.SONIC_BOOM, pos.x, pos.y + 1.5, pos.z, 1, 0.0, 0.0, 0.0, 0.0);
            this.playBossSound(world, SoundEvents.ENTITY_WARDEN_SONIC_BOOM, 1.3F, 0.90F);
            for (ServerPlayerEntity p : this.getNearbyPlayers(world, 10.0)) {
                p.damage(world, this.getDamageSources().magic(), 13.0F);
                this.applyRadialKnockback(p, pos, 1.65, 0.60);
                p.addStatusEffect(new StatusEffectInstance(StatusEffects.LEVITATION, 30, 0));
            }
        } else {
            // Eclipse Judgment Pillars
            this.playBossSound(world, SoundEvents.ENTITY_LIGHTNING_BOLT_IMPACT, 1.3F, 0.95F);
            List<ServerPlayerEntity> nearby = this.getNearbyPlayers(world, 26.0);
            for (Vec3d mark : this.markedPositions) {
                this.spawnParticlePillar(world, mark, 12.0, 16, ParticleTypes.END_ROD);
                this.spawnParticlePillar(world, mark, 10.0, 12, ParticleTypes.ELECTRIC_SPARK);
                this.spawnParticleRing(world, mark, 3.8, 22, ParticleTypes.SOUL_FIRE_FLAME, 0.4);
                for (ServerPlayerEntity p : nearby) {
                    if (p.getPos().squaredDistanceTo(mark) <= 3.8 * 3.8) {
                        p.damage(world, this.getDamageSources().magic(), 14.0F);
                        p.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 100, 1));
                    }
                }
            }
        }
    }

    @Override
    protected void dropBossLoot(ServerWorld world) {
        this.dropCustomItem(world, "celestial_blade", 1);
        this.dropCustomItem(world, "eclipse_sigil", 1);
        this.dropCustomItem(world, "adamantita_ingot", 8);
        this.dropCustomItem(world, "runestone_block", 12);
    }
}
"""

    # 6. 8 Hostile Mob Classes
    for ent in ENTITIES:
        if ent["kind"] != "hostile":
            continue
        cls = ent["entity_class"]
        eid = ent["id"]
        drop_item, drop_min, drop_max = ent["drop"]
        extra_imports = []
        extra_methods = []

        if eid in ("cinder_demon", "magma_crawler"):
            extra_imports.append("import net.minecraft.entity.Entity;")
            extra_methods.append("""
    @Override
    public boolean tryAttack(ServerWorld world, Entity target) {
        boolean hit = super.tryAttack(world, target);
        if (hit) {
            target.setOnFireFor(4.0F);
        }
        return hit;
    }""")
        elif eid == "soul_reaper":
            extra_imports.append("import net.minecraft.entity.Entity;")
            extra_imports.append("import net.minecraft.entity.LivingEntity;")
            extra_imports.append("import net.minecraft.entity.effect.StatusEffectInstance;")
            extra_imports.append("import net.minecraft.entity.effect.StatusEffects;")
            extra_methods.append("""
    @Override
    public boolean tryAttack(ServerWorld world, Entity target) {
        boolean hit = super.tryAttack(world, target);
        if (hit && target instanceof LivingEntity living) {
            living.addStatusEffect(new StatusEffectInstance(StatusEffects.WITHER, 60, 0));
        }
        return hit;
    }""")
        elif eid == "void_wraith":
            extra_imports.append("import net.minecraft.entity.Entity;")
            extra_imports.append("import net.minecraft.entity.LivingEntity;")
            extra_imports.append("import net.minecraft.entity.effect.StatusEffectInstance;")
            extra_imports.append("import net.minecraft.entity.effect.StatusEffects;")
            extra_methods.append("""
    @Override
    public boolean tryAttack(ServerWorld world, Entity target) {
        boolean hit = super.tryAttack(world, target);
        if (hit && target instanceof LivingEntity living) {
            living.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 60, 0));
        }
        return hit;
    }""")

        extra_imp_block = ("\n" + "\n".join(extra_imports)) if extra_imports else ""
        extra_meth_block = "".join(extra_methods)

        files[ENTITY_DIR / f"{cls}.java"] = f"""package com.aetheria.entity;
{extra_imp_block}
import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.ActiveTargetGoal;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.entity.ai.goal.RevengeGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.registry.Registries;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Identifier;
import net.minecraft.world.World;

public class {cls} extends HostileEntity {{
    public {cls}(EntityType<? extends HostileEntity> entityType, World world) {{
        super(entityType, world);
        this.experiencePoints = 12;
    }}

    public static DefaultAttributeContainer.Builder createAttributes() {{
        return HostileEntity.createHostileAttributes()
                .add(EntityAttributes.MAX_HEALTH, {ent['hp']})
                .add(EntityAttributes.MOVEMENT_SPEED, {ent['speed']})
                .add(EntityAttributes.ATTACK_DAMAGE, {ent['attack']})
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, {ent['kb_res']})
                .add(EntityAttributes.ARMOR, {ent['armor']})
                .add(EntityAttributes.FOLLOW_RANGE, 28.0);
    }}

    @Override
    protected void initGoals() {{
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new MeleeAttackGoal(this, 1.1, false));
        this.goalSelector.add(5, new WanderAroundFarGoal(this, 0.85));
        this.goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 16.0F));
        this.goalSelector.add(7, new LookAroundGoal(this));

        this.targetSelector.add(1, new RevengeGoal(this));
        this.targetSelector.add(2, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }}
{extra_meth_block}
    @Override
    public void onDeath(DamageSource damageSource) {{
        super.onDeath(damageSource);
        if (this.getWorld() instanceof ServerWorld serverWorld) {{
            Item item = Registries.ITEM.get(Identifier.of("aetheria", "{drop_item}"));
            if (item != Items.AIR) {{
                int count = {drop_min} + this.random.nextInt({drop_max - drop_min + 1});
                this.dropStack(serverWorld, new ItemStack(item, count));
            }}
        }}
    }}
}}
"""

    # 7. Interactive AetheriaNpcEntity
    files[ENTITY_DIR / "AetheriaNpcEntity.java"] = """package com.aetheria.entity;

import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.LookAroundGoal;
import net.minecraft.entity.ai.goal.LookAtEntityGoal;
import net.minecraft.entity.ai.goal.SwimGoal;
import net.minecraft.entity.ai.goal.WanderAroundFarGoal;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.world.World;

/**
 * Interactive RPG NPC shared by npc_elder, npc_merchant, and npc_trainer.
 * Delivers Portuguese RPG lore, class advice, crafting tips, and boss hints on right-click.
 */
public class AetheriaNpcEntity extends PathAwareEntity {
    private static final String[] ELDER_LINES = {
        "§6[Ancião de Aetheria] §fOs quatro Selos dos Reinos despertaram. Pressione §e[K]§f para abrir o Menu RPG e escolher sua classe!",
        "§6[Ancião de Aetheria] §fNo Nether de §cUmbra Pyra§f ergue-se a Catedral Abobadada — morada de §cIgnaroth§f e seus Rastejadores de Magma.",
        "§6[Ancião de Aetheria] §fViaje ao §bÉter Celeste§f e ao §5Abismo Estelar§f usando a Bússola Dimensional ou o Núcleo de Portal.",
        "§6[Ancião de Aetheria] §fUse §e[R]§f e §d[G]§f (ou os atalhos ⚡1/⚡2) para lançar suas magias de classe em combate!"
    };

    private static final String[] MERCHANT_LINES = {
        "§a[Mercador Rúnico] §fForje minérios de §eÂmbar§f, §7Aço§f, §bMithril§f e §5Adamantita§f para evoluir seu arsenal!",
        "§a[Mercador Rúnico] §fUse o §6Martelo Rúnico§f segurando sua arma na outra mão para reforjá-la até §d+5 MÍTICO§f!",
        "§a[Mercador Rúnico] §fOs chefes de Aetheria dropam relíquias únicas: §cMontante de Ignis§f, §bLâmina Celestial§f e §5Selo do Eclipse§f.",
        "§a[Mercador Rúnico] §fGuarde seus §cFragmentos de Ignis§f e §bEssências do Éter§f para criar equipamentos lendários!"
    };

    private static final String[] TRAINER_LINES = {
        "§b[Mestre de Combate] §fObserve os anéis de partículas dos Chefes! Todo poder especial tem um aviso antes do impacto.",
        "§b[Mestre de Combate] §fContra o §6Golem Ancestral§f, recue quando o Martelo Sísmico brilhar; contra o §bArconte§f, saia das marcas do Julgamento!",
        "§b[Mestre de Combate] §fO §5Cristal de Fenda§f invoca 5 ondas de desafio arcano — ótimo para farmar XP e subir de nível rápido!",
        "§b[Mestre de Combate] §fCombine §e[R]§f + ataques corpo a corpo e alterne o HUD com §e[H]§f para dominar qualquer arena!"
    };

    private int dialogueCursor = 0;

    public AetheriaNpcEntity(EntityType<? extends PathAwareEntity> entityType, World world) {
        super(entityType, world);
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return PathAwareEntity.createMobAttributes()
                .add(EntityAttributes.MAX_HEALTH, 400.0)
                .add(EntityAttributes.MOVEMENT_SPEED, 0.16)
                .add(EntityAttributes.KNOCKBACK_RESISTANCE, 1.0);
    }

    @Override
    protected void initGoals() {
        this.goalSelector.add(0, new SwimGoal(this));
        this.goalSelector.add(2, new LookAtEntityGoal(this, PlayerEntity.class, 10.0F));
        this.goalSelector.add(4, new WanderAroundFarGoal(this, 0.45));
        this.goalSelector.add(5, new LookAroundGoal(this));
    }

    @Override
    public boolean cannotDespawn() {
        return true;
    }

    @Override
    protected ActionResult interactMob(PlayerEntity player, Hand hand) {
        if (!this.getWorld().isClient && hand == Hand.MAIN_HAND) {
            String[] pool;
            if (this.getType() == ModEntities.NPC_MERCHANT) {
                pool = MERCHANT_LINES;
            } else if (this.getType() == ModEntities.NPC_TRAINER) {
                pool = TRAINER_LINES;
            } else {
                pool = ELDER_LINES;
            }
            String line = pool[this.dialogueCursor % pool.length];
            this.dialogueCursor++;
            player.sendMessage(Text.literal(line), false);
            this.playSound(SoundEvents.ENTITY_VILLAGER_YES, 1.0F, 1.0F);
        }
        return ActionResult.SUCCESS;
    }
}
"""

    # 8. ModEntities.java (exact contract)
    const_decls = []
    attr_regs = []
    for ent in ENTITIES:
        const = ent["const"]
        cls = ent["entity_class"]
        eid = ent["id"]
        w = _fmt_f(ent["width"])
        h = _fmt_f(ent["height"])
        sg = ent["spawn_group"]
        fire_str = ".makeFireImmune()" if ent["fire_immune"] else ""
        track = 10 if ent["kind"] == "boss" else 8
        const_decls.append(
            f"    public static final EntityType<{cls}> {const} = registerEntity(\n"
            f'            "{eid}",\n'
            f"            EntityType.Builder.create({cls}::new, SpawnGroup.{sg})\n"
            f"                    .dimensions({w}, {h}){fire_str}.maxTrackingRange({track})\n"
            f"    );"
        )
        attr_regs.append(
            f"        FabricDefaultAttributeRegistry.register({const}, {cls}.createAttributes());"
        )

    files[ENTITY_DIR / "ModEntities.java"] = f"""package com.aetheria.entity;

import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.entity.SpawnLocationTypes;
import net.minecraft.entity.SpawnRestriction;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.util.Identifier;
import net.minecraft.world.Heightmap;

/**
 * Registers all 15 Aetheria RPG v4.0.0 EntityTypes, attributes, and Nether/realm SpawnRestrictions
 * for Minecraft Java Edition 1.21.4 (Yarn 1.21.4+build.8).
 */
public final class ModEntities {{
{chr(10).join(const_decls)}

    private ModEntities() {{
    }}

    private static <T extends Entity> EntityType<T> registerEntity(String name, EntityType.Builder<T> builder) {{
        RegistryKey<EntityType<?>> key = RegistryKey.of(RegistryKeys.ENTITY_TYPE, Identifier.of("aetheria", name));
        return Registry.register(Registries.ENTITY_TYPE, key, builder.build(key));
    }}

    public static void register() {{
{chr(10).join(attr_regs)}

        // Natural spawn restrictions for Umbra Pyra (Nether) & custom realm mobs
        SpawnRestriction.register(
                CINDER_DEMON,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                MAGMA_CRAWLER,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                SOUL_REAPER,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                AETHER_VALKYRIE,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
        SpawnRestriction.register(
                VOID_WRAITH,
                SpawnLocationTypes.ON_GROUND,
                Heightmap.Type.MOTION_BLOCKING_NO_LEAVES,
                HostileEntity::canSpawnIgnoreLightLevel
        );
    }}
}}
"""

    return files


def main() -> None:
    regen_all = "--regen-all" in sys.argv
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    TEX_OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Repack all 15 entity textures to Java box-UV atlases & regenerate all 15 EntityModel classes
    model_stats: list[tuple[str, str, int, int, int, int]] = []
    for ent in ENTITIES:
        src, bone_cnt, cube_cnt, atlas_w, atlas_h = generate_model_class(ent)
        out_path = MODEL_DIR / f"{ent['model_class']}.java"
        out_path.write_text(src, encoding="utf-8")
        model_stats.append((ent["id"], ent["model_class"], bone_cnt, cube_cnt, atlas_w, atlas_h))

    # 2. Only write render infra & entity classes if --regen-all or file missing
    render_written = 0
    entity_written = 0
    if regen_all:
        ENTITY_DIR.mkdir(parents=True, exist_ok=True)
        RENDER_DIR.mkdir(parents=True, exist_ok=True)
    for path, content in generate_render_infra().items():
        if regen_all or not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            render_written += 1
    for path, content in generate_entity_classes().items():
        if regen_all or not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            entity_written += 1

    print(
        f"Generated {len(model_stats)} EntityModel classes + Java box-UV PNG atlases "
        f"(render infra written: {render_written}, entity classes written: {entity_written}):"
    )
    for eid, mcls, bcnt, ccnt, aw, ah in model_stats:
        print(f"  - {eid:18s} -> {mcls:24s} ({bcnt:2d} bones, {ccnt:2d} cubes, atlas {aw}x{ah})")


if __name__ == "__main__":
    main()
