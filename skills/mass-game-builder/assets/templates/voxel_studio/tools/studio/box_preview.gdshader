// box_preview.gdshader - The look of single boxes (letters, crumbs, ropes, stones) in the preview of the scene editor.
// TALKS TO: scene_stage.gd _show_boxes(). COLOR: colour (linear). INSTANCE_CUSTOM: metal, glow, rough.
shader_type spatial;

varying flat vec3 look;

void vertex() {
	look = INSTANCE_CUSTOM.xyz;
}

void fragment() {
	ALBEDO = COLOR.rgb;
	METALLIC = 0.35 * look.x;
	ROUGHNESS = look.z;
	EMISSION = COLOR.rgb * look.y;
}
