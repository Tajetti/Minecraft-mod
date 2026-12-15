"""Writes a self-contained HTML isometric preview of a StructureBuilder.

Not a real renderer: blocks are flat-colored boxes (stairs, fences, carpets and
a few others get a rough shape), enough to judge silhouette, proportions and
layout before loading the structure in the game.
"""
import json

TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<title>__TITLE__</title>
<style>
  body { margin: 0; background: #1b1f24; color: #e6e6e6; font: 14px system-ui, sans-serif; }
  header { display: flex; gap: 16px; align-items: center; padding: 10px 16px; flex-wrap: wrap; }
  h1 { font-size: 16px; margin: 0 8px 0 0; }
  button { background: #2d333b; color: #e6e6e6; border: 1px solid #444c56; border-radius: 6px; padding: 6px 12px; cursor: pointer; }
  button:hover { background: #373e47; }
  label { display: flex; gap: 8px; align-items: center; }
  canvas { display: block; margin: 0 auto; max-width: 100%; height: auto; }
</style>
</head>
<body>
<header>
  <h1>__TITLE__</h1>
  <button id="rotate">Girar 90°</button>
  <label>Corte até a altura <input id="cut" type="range" min="0" max="0" value="0"> <span id="cutValue"></span></label>
</header>
<canvas id="c"></canvas>
<script>
const BLOCKS = __DATA__;

const COLORS = {
  grass_block: "#5d8f3a", dirt: "#7a5535", coarse_dirt: "#6b4a2f", dirt_path: "#9a7b4f",
  packed_mud: "#8d6b4a", mud_bricks: "#8f6e55", mud: "#3d3530",
  cobblestone: "#7d7d7d", mossy_cobblestone: "#6a7a58", stone: "#8a8a8a",
  spruce_log: "#3d2c1c", stripped_spruce_log: "#73583a", spruce_planks: "#6e5232",
  spruce_stairs: "#6e5232", spruce_fence: "#5a4128", spruce_door: "#5f4630", spruce_trapdoor: "#5f4630",
  oak_log: "#6b5130", stripped_oak_log: "#b0915a", oak_planks: "#a2834f",
  dark_oak_log: "#3a2a17", dark_oak_planks: "#42301a", dark_oak_stairs: "#42301a", dark_oak_fence: "#3a2a17",
  hay_block: "#c9a227", bone_block: "#e3dcc2", skeleton_skull: "#d9d9d9",
  campfire: "#d0601e", lantern: "#f0b84a", torch: "#f5c542",
  brown_bed: "#6b4423", red_bed: "#9e2b25", brown_carpet: "#6b4423", red_carpet: "#9e2b25",
  barrel: "#8b6a3e", decorated_pot: "#a0522d", chest: "#a0702c",
  water: "#3f6fd8", farmland: "#5a3d22", wheat: "#d8c25a", carrots: "#e08a2a", potatoes: "#b9a14a",
  beetroots: "#8e2a3a", bamboo: "#6f9a2a", rooted_dirt: "#8c6a4a", gravel: "#8a8580",
  terracotta: "#985e43", acacia_planks: "#a8583a", acacia_stairs: "#a8583a", acacia_slab: "#a8583a",
  acacia_fence: "#a8583a", acacia_fence_gate: "#a8583a", stripped_spruce_log: "#73583a", spruce_slab: "#6e5232",
  cobblestone_slab: "#7d7d7d", smoker: "#5a5550", crafting_table: "#8a6238",
  red_glazed_terracotta: "#b5342c", cyan_glazed_terracotta: "#3a8a8f", orange_glazed_terracotta: "#d58a2f",
  white_glazed_terracotta: "#e8e3d8", light_blue_glazed_terracotta: "#5ab0d8",
  brown_wall_banner: "#6b4423", orange_wall_banner: "#e07b1a", red_wall_banner: "#a8302a",
  white_wall_banner: "#ececec", black_wall_banner: "#222222", yellow_wall_banner: "#f0c32a",
  sand: "#dbd3a0", sandstone: "#d8cb9b", smooth_sandstone: "#e0d6a6", cut_sandstone: "#d6c894",
  chiseled_sandstone: "#cbbb86", smooth_sandstone_stairs: "#e0d6a6", smooth_sandstone_slab: "#e0d6a6",
  polished_granite: "#a0695a", granite: "#95675a", bricks: "#96503f", brick_stairs: "#96503f",
  red_wool: "#a12722", yellow_wool: "#f0c32a", yellow_carpet: "#f0c32a", white_carpet: "#e9ecec",
  orange_carpet: "#e07b1a", jungle_log: "#5a4a2a", jungle_leaves: "#3f8a22", ladder: "#9a7a48",
  vine: "#3f7a22", dead_bush: "#8a6a3a", grass: "#5d8f3a", cactus: "#4f7f26", sugar_cane: "#8fbd5a",
  water_cauldron: "#4a6fa8", flowering_azalea_leaves: "#6f8a3a", potted_cactus: "#7a4030",
  stripped_spruce_log: "#73583a", jungle_planks: "#a0734f", jungle_stairs: "#a0734f", jungle_fence: "#a0734f",
  stripped_jungle_log: "#ab8457", mud_brick_wall: "#8f6e55", composter: "#7a5a2f",
  snow: "#f7fafc", snow_block: "#eef3f6", ice: "#9cc0f0", spruce_leaves: "#4a7a4a", podzol: "#6b4a26",
  stone_bricks: "#7b7b7b", soul_campfire: "#3fd0e0", soul_lantern: "#5fe0f0", anvil: "#444444",
  grindstone: "#8a8a8a", smithing_table: "#3a3a4a", spruce_fence_gate: "#5a4128",
  acacia_log: "#676157", stripped_acacia_log: "#ae5d3b", acacia_door: "#a8583a", acacia_trapdoor: "#a8583a",
  acacia_leaves: "#3f8a22", bamboo_planks: "#d4c45a", green_glazed_terracotta: "#5f8a2a",
  yellow_glazed_terracotta: "#e8c040", black_glazed_terracotta: "#2a2a2a", target: "#e8d8c8",
  furnace: "#6a6a6a", brick_slab: "#96503f", tall_grass: "#5d8f3a", brown_terracotta: "#4d3323",
  red_terracotta: "#8f3d2e", black_carpet: "#222222", orange_bed: "#e07b1a", mud: "#3d3530",
  red_sand: "#be6621", white_terracotta: "#d1b2a1", dark_oak_slab: "#422b15", stripped_dark_oak_log: "#60462b",
  birch_fence: "#e8e2c8", brick_wall: "#96503f", skeleton_wall_skull: "#e0e0d8", andesite: "#8a8a8a",
  stone_slab: "#9e9e9e", white_wool: "#ececec", light_gray_wool: "#9d9d97", granite_stairs: "#95675a",
  granite_slab: "#95675a", blast_furnace: "#555555", mud_brick_slab: "#8f6e55",
  fern: "#4f7f3a", smooth_stone_slab: "#a0a0a0",
  // primordial blocks
  cave_stone: "#8a8a86", cave_stone_mossy: "#6f8250", cave_stone_cracked: "#83837e",
  cave_painting_mammoth: "#9a5a48", cave_painting_hunter: "#9a5a48", cave_painting_sun: "#a89458",
  cave_painting_moon: "#b8b4a4", cave_painting_skaal: "#5a5a58",
  carved_stone: "#9c9c98", carved_stone_mossy: "#83906c", carved_stone_cracked: "#8e8e8a",
  carved_stone_sun: "#9c9c98", carved_stone_moon: "#9c9c98", carved_stone_fire: "#9c9c98", carved_stone_thunder: "#9c9c98",
  totem_pole: "#6a4a30", totem_sun: "#b08a3a", totem_moon: "#8a7a68", totem_fire: "#9a4a30",
  totem_thunder: "#7a6a5a", totem_hunter: "#8a5a40", thatch: "#c9a24a", thatch_stairs: "#c9a24a",
  thatch_slab: "#c9a24a", fur_rug: "#8a6038", wattle_and_daub: "#a8865a", drying_rack: "#5a4128", spear_rack: "#6a5030",
  skeleton_cross: "#d8d0b8", fallen_winged_totem: "#6a4a30", winged_totem: "#6a4a30", loose_bone: "#e2d8be",
};
Object.assign(COLORS, __TINTS__);
const GROUND = "__GROUND__";

const SMALL = {  // [width, height] as a fraction of a block, centered horizontally
  spruce_fence: [0.3, 1], dark_oak_fence: [0.3, 1], oak_fence: [0.3, 1], acacia_fence: [0.3, 1],
  acacia_fence_gate: [0.3, 0.9], bamboo: [0.35, 1], beetroots: [0.8, 0.4],
  dead_bush: [0.7, 0.7], grass: [0.7, 0.6], cactus: [0.85, 1], sugar_cane: [0.6, 1],
  potted_cactus: [0.4, 0.6], white_carpet: [1, 0.08], yellow_carpet: [1, 0.08], orange_carpet: [1, 0.08],
  jungle_fence: [0.3, 1], mud_brick_wall: [0.5, 1],
  snow: [1, 0.125], soul_campfire: [1, 0.45], soul_lantern: [0.4, 0.5], spruce_fence_gate: [0.3, 0.9],
  anvil: [0.8, 1], grindstone: [0.6, 0.8],
  tall_grass: [0.8, 1], black_carpet: [1, 0.08], orange_bed: [1, 0.56],
  birch_fence: [0.3, 1], brick_wall: [0.6, 1], skeleton_wall_skull: [0.5, 0.5],
  fur_rug: [1, 0.08], drying_rack: [0.6, 1], spear_rack: [0.6, 1], fern: [0.7, 0.6],
  skeleton_cross: [0.4, 1], fallen_winged_totem: [1, 0.75], loose_bone: [0.8, 0.12],
  brown_carpet: [1, 0.08], red_carpet: [1, 0.08],
  skeleton_skull: [0.5, 0.5], lantern: [0.4, 0.5], torch: [0.15, 0.6],
  campfire: [1, 0.45], brown_bed: [1, 0.56], red_bed: [1, 0.56],
  wheat: [0.8, 0.8], carrots: [0.8, 0.4], potatoes: [0.8, 0.4], decorated_pot: [0.7, 0.9],
};

const FACING = { north: [0, -1], south: [0, 1], east: [1, 0], west: [-1, 0] };

let rotation = 0;
const maxY = Math.max(...BLOCKS.map(b => b[1]));
const cut = document.getElementById("cut");
cut.max = maxY; cut.value = maxY;
const cutValue = document.getElementById("cutValue");

function rot(x, z) {
  for (let i = 0; i < rotation; i++) { [x, z] = [-z, x]; }
  return [x, z];
}

function shade(hex, f) {
  const n = parseInt(hex.slice(1), 16);
  const r = Math.min(255, ((n >> 16) & 255) * f), g = Math.min(255, ((n >> 8) & 255) * f), b = Math.min(255, (n & 255) * f);
  return `rgb(${r|0},${g|0},${b|0})`;
}

function draw() {
  cutValue.textContent = cut.value;
  const limit = +cut.value;
  const S = 16;
  const proj = (x, y, z) => [(x - z) * S, (x + z) * S / 2 - y * S];

  const boxes = [];
  const occupied = new Set();
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (const [bx, by, bz, fullName, props] of BLOCKS) {
    const [x, z] = rot(bx, bz);
    minX = Math.min(minX, x); maxX = Math.max(maxX, x); minZ = Math.min(minZ, z); maxZ = Math.max(maxZ, z);
    if (by === 0) occupied.add(x + "," + z);
    if (by > limit) continue;
    const name = fullName.replace(/^[a-z0-9_]+:/, "");
    const color = COLORS[name] || "#c040c0";
    if (name.endsWith("_stairs") && props.half !== "top") {
      boxes.push([x, by, z, x + 1, by + 0.5, z + 1, color]);
      let [fx, fz] = rot(...FACING[props.facing]);
      const x0 = fx === 1 ? x + 0.5 : x, x1 = fx === -1 ? x + 0.5 : x + 1;
      const z0 = fz === 1 ? z + 0.5 : z, z1 = fz === -1 ? z + 0.5 : z + 1;
      boxes.push([x0, by + 0.5, z0, x1, by + 1, z1, color]);
    } else if (name.endsWith("_slab")) {
      const y0 = props.type === "top" ? by + 0.5 : by;
      boxes.push([x, y0, z, x + 1, y0 + (props.type === "double" ? 1 : 0.5), z + 1, color]);
    } else if (name.endsWith("_trapdoor") && props.open !== "true") {
      const y0 = props.half === "top" ? by + 0.81 : by;
      boxes.push([x, y0, z, x + 1, y0 + 0.19, z + 1, color]);
    } else if (name === "vine") {
      const t = 0.08;
      for (const side of ["north", "east", "south", "west"]) {
        if (props[side] !== "true") continue;
        let [sx, sz] = rot(...FACING[side]);
        const x0 = sx === 1 ? x + 1 - t : x, x1 = sx === -1 ? x + t : x + 1;
        const z0 = sz === 1 ? z + 1 - t : z, z1 = sz === -1 ? z + t : z + 1;
        boxes.push([x0, by, z0, x1, by + 1, z1, color]);
      }
    } else if (name.endsWith("_wall_banner") || name === "ladder") {
      let [fx, fz] = rot(...FACING[props.facing]);
      const t = 0.12;
      const x0 = fx === 1 ? x : fx === -1 ? x + 1 - t : x + 0.1, x1 = fx === 1 ? x + t : fx === -1 ? x + 1 : x + 0.9;
      const z0 = fz === 1 ? z : fz === -1 ? z + 1 - t : z + 0.1, z1 = fz === 1 ? z + t : fz === -1 ? z + 1 : z + 0.9;
      boxes.push(name === "ladder" ? [x0, by, z0, x1, by + 1, z1, color] : [x0, by - 0.8, z0, x1, by + 0.95, z1, color]);
    } else if (SMALL[name]) {
      const [w, h] = SMALL[name];
      const yo = name === "lantern" && props.hanging === "true" ? 1 - h : 0;
      boxes.push([x + (1 - w) / 2, by + yo, z + (1 - w) / 2, x + (1 + w) / 2, by + yo + h, z + (1 + w) / 2, color]);
    } else {
      boxes.push([x, by, z, x + 1, by + 1, z + 1, color]);
    }
  }

  const margin = 4;
  for (let x = minX - margin; x <= maxX + margin; x++) {
    for (let z = minZ - margin; z <= maxZ + margin; z++) {
      if (!occupied.has(x + "," + z)) boxes.push([x, 0, z, x + 1, 1, z + 1, GROUND]);
    }
  }

  boxes.sort((a, b) => (a[0] + a[2] + a[1]) - (b[0] + b[2] + b[1]) || a[1] - b[1]);

  let pMinX = Infinity, pMaxX = -Infinity, pMinY = Infinity, pMaxY = -Infinity;
  for (const bx of boxes) {
    for (const [x, y, z] of [[bx[0], bx[1], bx[2]], [bx[3], bx[4], bx[5]], [bx[0], bx[4], bx[5]], [bx[3], bx[1], bx[2]], [bx[3], bx[4], bx[2]], [bx[0], bx[4], bx[2]]]) {
      const [px, py] = proj(x, y, z);
      pMinX = Math.min(pMinX, px); pMaxX = Math.max(pMaxX, px); pMinY = Math.min(pMinY, py); pMaxY = Math.max(pMaxY, py);
    }
  }
  const canvas = document.getElementById("c");
  const pad = 20;
  canvas.width = pMaxX - pMinX + pad * 2;
  canvas.height = pMaxY - pMinY + pad * 2;
  const ctx = canvas.getContext("2d");
  ctx.translate(pad - pMinX, pad - pMinY);

  const face = (pts, fill) => {
    ctx.beginPath();
    pts.forEach(([x, y, z], i) => { const [px, py] = proj(x, y, z); i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); });
    ctx.closePath();
    ctx.fillStyle = fill; ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,0.25)"; ctx.lineWidth = 1; ctx.stroke();
  };
  for (const [x0, y0, z0, x1, y1, z1, color] of boxes) {
    face([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], shade(color, 1.0));
    face([[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]], shade(color, 0.78));
    face([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], shade(color, 0.62));
  }
}

document.getElementById("rotate").onclick = () => { rotation = (rotation + 1) % 4; draw(); };
cut.oninput = draw;
draw();
</script>
</body>
</html>
"""


def write_preview(builder, path, title, ground="#5d8f3a", tints=None):
    """ground: color of the terrain drawn around the structure.
    tints: per-block color overrides, e.g. biome-tinted grass/leaves."""
    blocks = [[x, y, z, name, props] for x, y, z, name, props in builder.export_blocks()]
    min_y = min(b[1] for b in blocks)
    for b in blocks:
        b[1] -= min_y
    html = (TEMPLATE.replace("__TITLE__", title).replace("__DATA__", json.dumps(blocks))
            .replace("__TINTS__", json.dumps(tints or {})).replace("__GROUND__", ground))
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
