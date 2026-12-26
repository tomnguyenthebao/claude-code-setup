---
name: roblox-3d-model
description: Use in Operation Core when a model, room or prop is made in Blender (Blender MCP) and brought into Roblox Studio as FBX, or when choosing materials, colours or textures for imported or built geometry. Covers export settings, the owner's import step, and the fixes needed after import.
---

# Blender to Studio for Operation Core

## In Blender
- Check `get_addon_status` first. If Blender is unreachable, the owner must open Blender and start the MCP server: N-panel, MCP tab. If the addon is missing: `uvx mcp-for-blender install-addon`, then enable "Interface: Blender MCP".
- Work in studs: 1 Blender unit = 1 stud, +Z up. Give every object a clear name (`Room_Part`, `D_` prefix for decor). Studio keeps the names, and scripts find parts by name.
- Use one material per object, named `BO_<Look>`, and save a name-to-material JSON next to the FBX. Blender colours don't carry over reliably, so Studio re-applies looks from that map.
- Before exporting, **unhide every collection**. Objects in hidden collections export at the wrong place (the arena dome came in at the origin).
- Export: `bpy.ops.export_scene.fbx(object_types={'MESH'}, apply_unit_scale=True, bake_space_transform=True, axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE')` into `RobloxPlugins/blender/`. Save the `.blend` beside it.
- Preview renders use the "Standard" view transform; AgX washes orange to peach.
- Keep poly counts modest (the whole castle was about 26k triangles). Prefer more simple parts over one dense mesh.

## The import (owner's step)
- Claude cannot push files into Studio. The owner runs `File > Import 3D` in the right place, ticks **Insert In Workspace**, picks scale unit **Stud**, and presses **Import**.
- Afterwards, check that the model really exists: count MeshParts in Workspace. Twice the importer closed without inserting anything.

## Fix-up after import
- **Scale:** imports come in too big despite "Stud" (12.8x and 100x both seen), so never assume a factor. Measure one known part (for example a 60-stud floor) and `Model:ScaleTo(GetScale() * known / measured)`.
- **Mirror:** the importer flips X. Layouts stay valid; just read positions from Studio, not from Blender.
- **Place:** `PivotTo` so the key floor sits at the intended height; re-place anything that came in wrong (check bounding boxes).
- **Anchor** every part.
- **Collision:** decor is non-collide and non-query; floors, walls and steps stay solid. Then walk-test.
- **Looks:** set Roblox materials from the JSON map by name rule, and store the rule in an attribute (`Look`). Glow: Neon (55% in the Rookery). Holograms: ForceField. Glass: Glass plus transparency. Ice: opaque SmoothPlastic or painted texture, never Ice, Glass or Glacier (vfx `core/look-rules.md`).

## Textures and materials
- All main body and gear meshes get painted two-tone textures (light and shadow tone). Built-in materials and plain colours only for small or hidden parts.
- Use the Studio MCP's `generate_material` or `generate_texture` only for rough concepts or when the owner asks.
- Never insert Creator Store models that contain scripts. Mesh or audio IDs are fine; check that audio can actually play in the experience.

## Verify
- Screenshot inside each room (explicit camera points), then reset the Edit camera to `Fixed`.
- Playtest: pivot through each room and raycast for the floor; read the console.

## Lessons
- Add a visor only when the owner asks. Then copy Visor* parts from an existing hero's Gear, head-relative, instead of modelling a new face piece.
- Armor pads must read tough at game distance: jagged silhouette, layered lames, rivets, cracks; a smooth dome reads flat.
- Never shell hair with a scaled copy of the same mesh: z-fights (zebra).
- Blender headless: delete the factory-default Cube in clear().
