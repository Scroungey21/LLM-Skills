// voxel_paint.gdshader - The look of a model in the voxel painter: true colours, and thin lines between the cubes.
// TALKS TO: voxel_painter.gd. COLOR: tint and corner shade. UV: material code and cubes per cell.
shader_type spatial;
render_mode specular_disabled;

uniform float lines = 0.35;
instance uniform vec3 part_at = vec3(0.0);
varying vec3 cube;
varying flat float is_glowing;

void vertex() {
	cube = (VERTEX + part_at) * UV.y;
	is_glowing = float((int(UV.x + 0.5) >> 5) & 1);
}

void fragment() {
	vec3 away = 0.5 - abs(fract(cube) - 0.5);
	vec3 thin = fwidth(cube) * 1.1 + 0.0001;
	vec3 line = 1.0 - smoothstep(vec3(0.0), thin, away);
	// The side itself lies on a line in one direction: that one does not count.
	vec3 flat_way = step(thin * 0.2 + 0.002, fwidth(cube));
	float edge = max(line.x * flat_way.x, max(line.y * flat_way.y, line.z * flat_way.z)) * (1.0 - smoothstep(0.2, 0.5, max(thin.x, max(thin.y, thin.z))));
	ALBEDO = COLOR.rgb * (COLOR.a * 0.5 + 0.5) * (1.0 - edge * lines);
	EMISSION = COLOR.rgb * is_glowing * 0.7;
	ROUGHNESS = 0.8;
}
