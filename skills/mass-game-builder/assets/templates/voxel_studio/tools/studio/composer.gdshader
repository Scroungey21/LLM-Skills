// composer.gdshader - Puts a picture together: background, scene, glow of bright spots, dark corners, veil, title with edge and shadow.
// TALKS TO:  composer.gd sets everything here. The preview and the finished file use this same shader.
// EDIT HERE: BRIGHT_FROM: what is bright enough to glow. NIGHT: colour of the title's edge and shadow.
shader_type canvas_item;
render_mode unshaded, blend_disabled;

const int TAPS = 48;
const float BRIGHT_FROM = 0.62;
const vec3 NIGHT = vec3(0.05);

uniform sampler2D scene : filter_linear_mipmap, repeat_disable;          // colour already times alpha
uniform sampler2D back_picture : filter_linear_mipmap, repeat_disable;
uniform sampler2D title : filter_linear_mipmap, repeat_disable;          // colour already times alpha
uniform vec2 size = vec2(920.0, 430.0);
uniform bool has_small_versions = false;                                 // the finished render has them, the live preview has not
uniform int back_kind = 0;                                               // 0 colour, 1 picture, 2 clear
uniform vec4 back_colour : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform vec2 back_share = vec2(1.0);
uniform float glow = 0.0;
uniform float edges = 0.0;
uniform float blur = 0.0;
uniform float veil = 0.0;
uniform vec4 veil_colour : source_color = vec4(0.0);
uniform bool has_title = false;
uniform vec4 title_box = vec4(0.0, 0.0, 1.0, 1.0);                       // left, top, width, height in shares of the picture
uniform float dark = 0.5;
uniform float thick = 0.003;                                             // of the title's edge, as a share of the picture's width

// Points spread like a soft brush: many near the middle, few far away.
vec2 tap(int number) {
	float way = float(number) * 2.39996;
	return vec2(cos(way), sin(way)) * sqrt(-2.0 * log(1.0 - (float(number) + 0.5) / float(TAPS)));
}

vec4 scene_at(vec2 spot, float smaller) {
	vec4 found = has_small_versions ? textureLod(scene, spot, smaller) : textureLod(scene, spot, 0.0);
	if (back_kind == 2) {
		return found;
	}
	vec3 back = back_kind == 1 ? texture(back_picture, (spot - 0.5) * back_share + 0.5).rgb : back_colour.rgb;
	return vec4(found.rgb + back * (1.0 - found.a), 1.0);
}

vec4 title_at(vec2 spot, float smaller) {
	vec2 inside = (spot - title_box.xy) / title_box.zw;
	return any(lessThan(inside, vec2(0.0))) || any(greaterThan(inside, vec2(1.0))) ? vec4(0.0) : textureLod(title, inside, smaller);
}

float title_shadow(vec2 spot, float wide) {
	float sum = 0.0;
	float smaller = max(0.0, log2(wide * float(textureSize(title, 0).x) / title_box.z * 0.6));
	for (int number = 0; number < TAPS; number++) {
		sum += title_at(spot + tap(number) * wide * vec2(1.0, size.x / size.y), smaller).a;
	}
	return sum / float(TAPS);
}

void fragment() {
	vec2 pixel = 1.0 / size;
	vec4 whole = scene_at(UV, 0.0);
	if (blur > 0.0) {
		whole = vec4(0.0);
		for (int number = 0; number < TAPS; number++) {
			whole += scene_at(UV + tap(number) * blur * pixel, 0.0) / float(TAPS);
		}
	}
	if (back_kind != 2) {
		vec3 bright = vec3(0.0);
		for (int number = 0; glow > 0.0 && number < TAPS; number++) {
			for (int ring = 0; ring < 2; ring++) {
				float wide = ring == 0 ? 0.004 : 0.014;
				vec2 spot = UV + tap(number) * wide * vec2(1.0, size.x / size.y);
				bright += max(scene_at(spot, max(0.0, log2(wide * size.x * 0.4))).rgb - BRIGHT_FROM, vec3(0.0));
			}
		}
		whole.rgb = 1.0 - (1.0 - whole.rgb) * (1.0 - clamp(bright / float(TAPS) * glow, 0.0, 1.0));
		vec2 out_there = pow(abs(UV * 2.0 - 1.0), vec2(2.6));
		whole.rgb *= 1.0 - edges * clamp((out_there.x + out_there.y - 0.45) / 1.55, 0.0, 1.0);
		whole.rgb = mix(whole.rgb, veil_colour.rgb, veil);
	}
	if (has_title) {
		if (back_kind != 2 && dark > 0.0) {
			whole.rgb = mix(whole.rgb, NIGHT, min(1.0, title_shadow(UV, 0.05) * 1.5 * dark));
			whole.rgb = mix(whole.rgb, NIGHT, min(1.0, title_shadow(UV, 0.008) * 1.5 * 0.75));
		}
		float edge = 0.0;
		for (int number = 0; number < 24; number++) {
			float way = float(number) * 0.7854;
			float far = thick * (1.0 - float(number / 8) * 0.33);
			edge = max(edge, title_at(UV + vec2(cos(way), sin(way)) * far * vec2(1.0, size.x / size.y), 0.0).a);
		}
		whole = vec4(NIGHT, 1.0) * edge + whole * (1.0 - edge);
		vec4 letters = title_at(UV, 0.0);
		whole = letters + whole * (1.0 - letters.a);
	}
	COLOR = vec4(whole.rgb / max(whole.a, 0.0001), whole.a);
}
