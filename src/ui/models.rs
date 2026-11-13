//! 3D models for units, hero buildings and projectiles.
//!
//! The meshes are authored and exported by `scripts/build_models.py` (headless
//! Blender) to `assets/models/<category>/<id>.mesh`. Lighting is baked into
//! the vertex colours, because macroquad's default pipeline has none, so a
//! model is just coloured triangles: no texture, no shader.
//!
//! Models are stored in their own space (Y up, one unit per tile, standing on
//! y = 0, facing +Z) and transformed on the CPU into one reused scratch mesh
//! per draw. That keeps the renderer on macroquad's safe API and lets its
//! batcher merge consecutive units into a single draw call.

use crate::state::entities::EntityId;
use macroquad::models::Vertex;
use macroquad::prelude::*;
use macroquad_toolkit::assets::AssetManager;
use std::cell::RefCell;
use std::collections::HashMap;

const MAGIC: &[u8; 4] = b"DDM1";
const HEADER_LEN: usize = 12;
const VERTEX_LEN: usize = 16;

/// macroquad silently truncates any mesh that does not fit one draw call, and
/// its defaults (10,000 vertices / 5,000 indices) are far below a unit model.
/// `scripts/build_models.py` refuses to export anything larger than this.
const DRAW_CALL_VERTICES: usize = 20_000;
const DRAW_CALL_INDICES: usize = 60_000;

/// How quickly a unit turns to face the way it is walking (fraction per frame).
const TURN_RATE: f32 = 0.2;

/// One exported mesh, in model space.
pub struct Model {
    vertices: Vec<ModelVertex>,
    indices: Vec<u16>,
}

struct ModelVertex {
    position: Vec3,
    color: [u8; 4],
}

impl Model {
    /// Decode the `DDM1` layout written by `export_mesh` in the build script.
    pub fn parse(bytes: &[u8]) -> Result<Self, String> {
        if bytes.len() < HEADER_LEN || &bytes[0..4] != MAGIC {
            return Err("not a DDM1 mesh".to_string());
        }
        let vertex_count = read_u32(bytes, 4) as usize;
        let index_count = read_u32(bytes, 8) as usize;
        let indices_at = HEADER_LEN + vertex_count * VERTEX_LEN;
        if bytes.len() != indices_at + index_count * 2 {
            return Err(format!(
                "mesh is {} bytes but its header describes {} vertices and {} indices",
                bytes.len(),
                vertex_count,
                index_count
            ));
        }
        if vertex_count >= DRAW_CALL_VERTICES || index_count >= DRAW_CALL_INDICES {
            return Err(format!(
                "mesh has {vertex_count} vertices and {index_count} indices, over the draw-call budget"
            ));
        }

        let vertices = bytes[HEADER_LEN..indices_at]
            .as_chunks::<VERTEX_LEN>()
            .0
            .iter()
            .map(|v| ModelVertex {
                position: vec3(read_f32(v, 0), read_f32(v, 4), read_f32(v, 8)),
                color: [v[12], v[13], v[14], v[15]],
            })
            .collect();
        let indices: Vec<u16> = bytes[indices_at..]
            .as_chunks::<2>()
            .0
            .iter()
            .map(|i| u16::from_le_bytes(*i))
            .collect();
        if indices.iter().any(|&i| i as usize >= vertex_count) {
            return Err("mesh index points past its vertices".to_string());
        }
        Ok(Self { vertices, indices })
    }
}

fn read_u32(bytes: &[u8], at: usize) -> u32 {
    u32::from_le_bytes([bytes[at], bytes[at + 1], bytes[at + 2], bytes[at + 3]])
}

fn read_f32(bytes: &[u8], at: usize) -> f32 {
    f32::from_le_bytes([bytes[at], bytes[at + 1], bytes[at + 2], bytes[at + 3]])
}

/// Where a model goes and how it is tinted.
pub struct Placement {
    pub position: Vec3,
    /// Radians about Y; 0 faces +Z.
    pub yaw: f32,
    pub scale: Vec3,
    pub tint: Color,
}

impl Placement {
    pub fn at(position: Vec3) -> Self {
        Self {
            position,
            yaw: 0.0,
            scale: Vec3::ONE,
            tint: WHITE,
        }
    }
}

struct Heading {
    x: f32,
    z: f32,
    yaw: f32,
}

pub struct ModelCache {
    monsters: HashMap<String, Model>,
    heroes: HashMap<String, Model>,
    buildings: HashMap<String, Model>,
    projectiles: HashMap<String, Model>,
    /// Reused for every draw so placing a model allocates nothing.
    scratch: RefCell<Mesh>,
    /// Which way each unit last walked. Purely visual, so it lives here rather
    /// than in the simulation state.
    headings: RefCell<HashMap<EntityId, Heading>>,
}

impl ModelCache {
    pub fn new() -> Self {
        Self {
            monsters: HashMap::new(),
            heroes: HashMap::new(),
            buildings: HashMap::new(),
            projectiles: HashMap::new(),
            scratch: RefCell::new(Mesh {
                vertices: Vec::new(),
                indices: Vec::new(),
                texture: None,
            }),
            headings: RefCell::new(HashMap::new()),
        }
    }

    /// Load every model the content data can put on screen. A missing or
    /// broken mesh is reported and skipped; the renderer then falls back to
    /// that unit's sprite, so new roster entries stay playable before they
    /// are modelled.
    pub async fn load_all(
        assets: &AssetManager,
        game_data: Option<&crate::data::GameData>,
    ) -> Self {
        gl_set_drawcall_buffer_capacity(DRAW_CALL_VERTICES, DRAW_CALL_INDICES);

        let mut cache = Self::new();
        let Some(data) = game_data else {
            return cache;
        };
        for id in data.monsters.keys() {
            load_into(&mut cache.monsters, assets, data, "monsters", id).await;
        }
        for id in data.heroes.keys() {
            load_into(&mut cache.heroes, assets, data, "heroes", id).await;
        }
        for id in data.hero_buildings.keys() {
            load_into(&mut cache.buildings, assets, data, "buildings", id).await;
        }
        for id in ["melee", "arrow", "magic"] {
            load_into(&mut cache.projectiles, assets, data, "projectiles", id).await;
        }
        cache
    }

    pub fn monster(&self, id: &str) -> Option<&Model> {
        self.monsters.get(id)
    }

    pub fn hero(&self, id: &str) -> Option<&Model> {
        self.heroes.get(id)
    }

    pub fn building(&self, id: &str) -> Option<&Model> {
        self.buildings.get(id)
    }

    pub fn projectile(&self, id: &str) -> Option<&Model> {
        self.projectiles.get(id)
    }

    /// Draw `model` into the current 3D camera.
    pub fn draw(&self, model: &Model, placement: &Placement) {
        let (sin, cos) = placement.yaw.sin_cos();
        let tint = placement.tint;
        let mut mesh = self.scratch.borrow_mut();
        mesh.vertices.clear();
        mesh.vertices.extend(model.vertices.iter().map(|v| {
            let p = v.position * placement.scale;
            Vertex {
                position: vec3(
                    placement.position.x + p.x * cos + p.z * sin,
                    placement.position.y + p.y,
                    placement.position.z - p.x * sin + p.z * cos,
                ),
                uv: Vec2::ZERO,
                color: [
                    tinted(v.color[0], tint.r),
                    tinted(v.color[1], tint.g),
                    tinted(v.color[2], tint.b),
                    tinted(v.color[3], tint.a),
                ],
                normal: Vec4::ZERO,
            }
        }));
        mesh.indices.clone_from(&model.indices);
        draw_mesh(&mesh);
    }

    /// The yaw a unit should be drawn at this frame: it turns toward wherever
    /// it is walking and holds that when it stops. A unit seen for the first
    /// time faces the camera, so a freshly spawned minion shows its face.
    pub fn heading(&self, id: EntityId, x: f32, z: f32, camera: Vec3) -> f32 {
        let mut headings = self.headings.borrow_mut();
        let heading = headings.entry(id).or_insert_with(|| Heading {
            x,
            z,
            yaw: (camera.x - x).atan2(camera.z - z),
        });
        let (dx, dz) = (x - heading.x, z - heading.z);
        if dx * dx + dz * dz > 1e-6 {
            let target = dx.atan2(dz);
            let turn = (target - heading.yaw + std::f32::consts::PI)
                .rem_euclid(std::f32::consts::TAU)
                - std::f32::consts::PI;
            heading.yaw += turn * TURN_RATE;
        }
        heading.x = x;
        heading.z = z;
        heading.yaw
    }

    /// Forget units that no longer exist, so the heading memory cannot grow
    /// for the length of a long game.
    pub fn retain_headings(&self, alive: impl Fn(EntityId) -> bool) {
        self.headings.borrow_mut().retain(|id, _| alive(*id));
    }
}

fn tinted(channel: u8, factor: f32) -> u8 {
    (channel as f32 * factor).clamp(0.0, 255.0) as u8
}

/// A small per-unit colour shift, so a pack of goblins is not a row of clones.
/// Seed 0 means "no variation", matching the sprite variation cache.
pub fn seed_tint(visual_seed: u64) -> Color {
    if visual_seed == 0 {
        return WHITE;
    }
    let channel = |shift: u32| {
        let step = (visual_seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) >> shift) & 0xFF;
        0.88 + 0.24 * step as f32 / 255.0
    };
    Color::new(channel(8), channel(24), channel(40), 1.0)
}

async fn load_into(
    models: &mut HashMap<String, Model>,
    assets: &AssetManager,
    data: &crate::data::GameData,
    category: &str,
    id: &str,
) {
    let path = data.resolve_asset_path(&format!("assets/models/{category}/{id}.mesh"));
    match assets.load_bytes(&path).await {
        Ok(bytes) => match Model::parse(&bytes) {
            Ok(model) => {
                models.insert(id.to_string(), model);
            }
            Err(e) => println!("Unusable model {path} ({e}); drawing its sprite instead"),
        },
        Err(e) => println!("Missing model {path} ({e}); drawing its sprite instead"),
    }
}
