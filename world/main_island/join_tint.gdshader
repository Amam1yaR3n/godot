shader_type canvas_item;

// The six native motifs already contain chips, grass blades and loose stones.
// Shift each bank to the actual planting or paving material on that side.
uniform vec3 first_shift;
uniform vec3 second_shift;
varying vec4 tint;
void vertex() { tint = COLOR; }
void fragment() {
    vec4 ink = texture(TEXTURE, UV);
    vec3 shift = mix(first_shift, second_shift, step(0.5, UV.y));
    COLOR = vec4(clamp(ink.rgb + shift, vec3(0.0), vec3(1.0)), ink.a) * tint;
}
