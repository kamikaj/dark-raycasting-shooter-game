# Dark Raycasting Shooter Game

A first-person dark shooter built in Python with **Pygame** on top of a custom software **DDA (Digital Differential Analysis) raycasting** renderer. Inspired by classic 90s retro shooters, the game combines procedural dungeon layouts, dynamic difficulty scaling, enemy state machines, and an in-run XP upgrade system[cite: 2, 3, 4, 5, 9, 10].

![Project Preview](1.png)[cite: 10]

---

## Key Features & Gameplay Systems

* **DDA Raycasting & Texture Slicing:** Casts rays across the player's Field of View (FOV) to detect horizontal and vertical grid intersections, slice wall textures by hit offset, scale columns by distance, and correct fishbowl distortion[cite: 9, 10].
* **Camera Pitch, Lighting & Visual Feedback:** Supports vertical look (`pitch`) with clamped floor/sky rendering, a scrolling starfield sky, distance fog with point illumination near candles, a dynamic health-based grayscale screen effect, a minimap, and a liquid-style HP gauge[cite: 7, 8, 9].
* **Procedural Map Generation:** Generates a `16x9` grid with a carved `3x3` room, DFS-carved corridors, extra wall openings, randomized wall tile types, and a guaranteed clear spawn area[cite: 4].
* **Enemy AI & Line-of-Sight Checks:**
  * **`Monster1`:** Uses line-of-sight raycasting and axis-separated wall collision checks to chase and melee-attack the player[cite: 5].
  * **`TeleportingMonster`:** Tracks visibility and cooldowns to reposition out of sight or after taking damage, triggering a jumpscare attack if the player lets it complete its spotting sequence[cite: 5].
  * **Safe Respawning:** Validates candidate tiles against walls and checks whether a point is inside the player's FOV/line of sight before spawning[cite: 5].
* **Dynamic Difficulty & Spawn Scaling:** Tracks survival time, advances difficulty levels over time, applies a logarithmic stat multiplier (capped at `2.2x`), and scales active `Monster1` counts at higher difficulty tiers[cite: 3].
* **Level & Upgrade System:** Awards XP on kills, shifts the XP bar hue via HSV as levels rise, pauses gameplay on level-up, and lets the player choose between **Max HP (+20 & full heal)**, **Weapon Damage (+15)**, or **Movement Speed**[cite: 2].

---

## Core Raycasting Math

### 1. Grid Ray Intersections (DDA)
For each ray cast at angle $\theta$, the engine steps along horizontal and vertical grid lines from player origin $(o_x, o_y)$ to find the nearest wall hit[cite: 9, 10]:

$$
d_{\text{hor}} = \frac{y_{\text{hor}} - o_y}{\sin(\theta)}, \qquad d_{\text{vert}} = \frac{x_{\text{vert}} - o_x}{\cos(\theta)}
$$[cite: 9, 10]

### 2. Fishbowl Distortion Correction
Raw ray distance is multiplied by the cosine of the angle difference between the ray and the player's view direction so flat walls remain straight[cite: 9, 10]:

$$
\text{Corrected Depth} = \text{Raw Depth} \times \cos(\alpha_{\text{player}} - \theta_{\text{ray}})
$$[cite: 9, 10]

### 3. Projected Wall Height
Wall slice height on screen scales inversely with corrected depth[cite: 9, 10]:

$$
\text{Projected Height} = \frac{\text{Screen Distance}}{\text{Corrected Depth}}
$$[cite: 9, 10]

---

## Project Structure

| File | Responsibility |
| :--- | :--- |
| **`main.py`** | Main game loop, `delta_time` clock management, HUD rendering, survival time/best record tracking, and logarithmic difficulty & enemy spawn scaling[cite: 3]. |
| **`raycasting.py`** | DDA raycaster, camera `pitch` projection, wall texture slicing, and candle/distance shading[cite: 9]. |
| **`object_render.py`** | Starfield sky and floor gradient rendering, depth-sorted object drawing, texture loading, and health-based grayscale effect[cite: 7]. |
| **`map.py`** | Procedural `16x9` dungeon generator (`3x3` room + DFS corridors), `world_map` dictionary builder, and minimap drawing[cite: 4]. |
| **`player.py`** | WASD movement with wall collision, horizontal/vertical mouse look, shooting state, crosshair, and HP gauge[cite: 8]. |
| **`npc.py`** | Base `NPC` logic (line-of-sight raycast, hit detection, death/respawn) plus `Monster1` and `TeleportingMonster` behaviors[cite: 5]. |
| **`object_handler.py`** | Spawns and updates NPCs, static/animated sprites (such as candles), and medkits, including medkit respawning[cite: 6]. |
| **`level_system.py`** | XP tracking, HSV-based XP bar color progression, level-up pause overlay, and upgrade selection[cite: 2]. |
| **`screen.py`** | Start menu and game-over (`Zginąłeś!`) screens with button hover and click handling[cite: 11]. |

---

## 🛠️ Installation & Running

1. **Clone the repository:**
```bash
   git clone [https://github.com/kamikaj/dark-raycasting-shooter-game.git](https://github.com/kamikaj/dark-raycasting-shooter-game.git)
   cd dark-raycasting-shooter-game

2. **Run the game:**
```bash
    python main.py