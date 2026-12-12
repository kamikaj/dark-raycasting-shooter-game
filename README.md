# Dark Raycasting Shooter Game

A first-person dark shooter built in Python with **Pygame** on top of a custom software **DDA (Digital Differential Analysis) raycasting** renderer. Inspired by classic 90s retro shooters, the game combines procedural dungeon layouts, dynamic difficulty scaling, enemy state machines, and an in-run XP upgrade system.

![Project Preview](1.png)
![Project Preview](2.png)

---

## Key Features & Gameplay Systems

* **DDA Raycasting & Texture Slicing:** Casts rays across the player's Field of View (FOV) to detect horizontal and vertical grid intersections, slice `256x256` wall textures by hit offset, scale columns by distance, and correct fishbowl distortion.
* **Camera Pitch, Lighting & Visual Feedback:** Supports vertical look (`pitch`) with clamped floor/sky rendering, a scrolling starfield sky, distance fog with point illumination near candles, distance-based sprite shading (`BLEND_RGB_MULT`) while keeping candles and light sprites bright, a dynamic health-based grayscale screen effect, a minimap, and a liquid-style HP gauge.
* **Procedural Map Generation:** Generates a `16x9` grid with a carved `3x3` room, DFS-carved corridors, extra wall openings, randomized wall tile types, and a guaranteed clear spawn area.
* **Weapons, Pickups & Hazards:**
  * **Shotgun (`Weapon`):** Animated multi-frame firing/reload cycle (`deque` rotation) with configurable base damage (`25`) and level-up damage scaling.
  * **Medkits (`Medkit`):** Restores `50%` of the player's `max_health` on pickup and respawns in a free tile away from the player.
  * **Harming Candles (`HarmingCandle`):** Deals `10` damage on close contact with a `1000 ms` per-candle cooldown.
* **Enemy AI & Line-of-Sight Checks:**
  * **`Monster1`:** Uses line-of-sight raycasting and axis-separated wall collision checks to chase and melee-attack the player.
  * **`TeleportingMonster`:** Tracks visibility and cooldowns to reposition out of sight or after taking damage, triggering a jumpscare attack if the player lets it complete its spotting sequence.
  * **Safe Respawning:** Validates candidate tiles against walls and checks whether a point is inside the player's FOV/line of sight before spawning.
* **Dynamic Difficulty & Spawn Scaling:** Advances difficulty every `15000 ms` (`15s`), applies a logarithmic stat multiplier (capped at `2.2x`), and scales active `Monster1` counts at higher difficulty tiers.
* **Level & Upgrade System:** Awards `35 XP` per kill, shifts the XP bar hue via HSV as levels rise, pauses gameplay on level-up, and lets the player choose between **Max HP (+20 & full heal)**, **Weapon Damage (+15)**, or **Movement Speed**.
* **Audio System:** Initializes `pygame.mixer` for background theme audio, shotgun and enemy sound effects, player pain sounds, death audio, and occasional voice lines upon defeating enemies.

---

## Core Raycasting Math

### 1. Grid Ray Intersections (DDA)
For each ray cast at angle $\theta$, the engine steps along horizontal and vertical grid lines from player origin $(o_x, o_y)$ to find the nearest wall hit:

$$
d_{\text{hor}} = \frac{y_{\text{hor}} - o_y}{\sin(\theta)}, \qquad d_{\text{vert}} = \frac{x_{\text{vert}} - o_x}{\cos(\theta)}
$$

### 2. Fishbowl Distortion Correction
Raw ray distance is multiplied by the cosine of the angle difference between the ray and the player's view direction so flat walls remain straight:

$$
\text{Corrected Depth} = \text{Raw Depth} \times \cos(\alpha_{\text{player}} - \theta_{\text{ray}})
$$

### 3. Projected Wall Height
Wall slice height on screen scales inversely with corrected depth:

$$
\text{Projected Height} = \frac{\text{Screen Distance}}{\text{Corrected Depth}}
$$

---

## Project Structure

| File | Responsibility |
| :--- | :--- |
| **`main.py`** | Main game loop, `delta_time` clock management, HUD rendering, survival time/best record tracking, and logarithmic difficulty & enemy spawn scaling. |
| **`settings.py`** | Core configuration constants: resolution (`1600x900`), `FPS` (`60`), ray count, FOV, texture size, minimap/HP gauge layout, and difficulty interval. |
| **`raycasting.py`** | DDA raycaster, camera `pitch` projection, wall texture slicing, and candle/distance shading. |
| **`object_render.py`** | Starfield sky and floor gradient rendering, depth-sorted object drawing, texture loading, and health-based grayscale effect. |
| **`sprite_objects.py`** | Base `SpriteObject` projection and distance shading, `AnimatedSprite` frame cycling, `Medkit` healing pickup, and `HarmingCandle` hazard. |
| **`weapon.py`** | Shotgun sprite scaling, firing/reload animation state (`reloading`), and weapon damage handling. |
| **`map.py`** | Procedural `16x9` dungeon generator (`3x3` room + DFS corridors), `world_map` dictionary builder, and minimap drawing. |
| **`player.py`** | WASD movement with wall collision, horizontal/vertical mouse look, shooting state, crosshair, and HP gauge. |
| **`npc.py`** | Base `NPC` logic (line-of-sight raycast, hit detection, death/respawn) plus `Monster1` and `TeleportingMonster` behaviors. |
| **`object_handler.py`** | Spawns and updates NPCs, static/animated sprites (such as candles), and medkits, including medkit respawning. |
| **`sound.py`** | `pygame.mixer` audio loader and playback helpers for weapons, NPCs, music theme, and player pain/death/voice cues. |
| **`level_system.py`** | XP tracking, HSV-based XP bar color progression, level-up pause overlay, and upgrade selection. |
| **`screen.py`** | Start menu and game-over (`Zginąłeś!`) screens with button hover and click handling. |

---

## 🛠️ Installation & Running

1. **Clone the repository:**
```bash
   git clone [https://github.com/kamikaj/dark-raycasting-shooter-game.git](https://github.com/kamikaj/dark-raycasting-shooter-game.git)
   cd dark-raycasting-shooter-game
```
2. **Run the game:**
```bash
    python main.py
```
