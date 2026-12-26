// voxel_preview.gdshader - The look of voxel models in the preview of the scene editor: close to the final render, but quick.
// TALKS TO: meshes of voxel_file.gd mesh_of(). COLOR: tint and corner shade. UV.x: the material code (32 glow, 64 metal).
shader_type spatial;

uniform float glow_share = 0.45;
varying flat vec2 shine;               // glow, metal

void vertex() {
	int code = int(UV.x + 0.5);
	shine = vec2(float((code >> 5) & 1), float((code >> 6) & 1));
}

void fragment() {
	ALBEDO = COLOR.rgb * (COLOR.a * 0.45 + 0.55);
	METALLIC = 0.35 * shine.y * (1.0 - shine.x);
	ROUGHNESS = 0.5;
	EMISSION = COLOR.rgb * shine.x * (2.2 - 1.8 * shine.y) * glow_share;
}
