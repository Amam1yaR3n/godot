shader_type canvas_item;
render_mode unshaded;
uniform sampler2D scene_color : hint_screen_texture, repeat_disable, filter_nearest;
uniform float strength : hint_range(0.0,1.0) = 0.0;
uniform float blackout : hint_range(0.0,1.0) = 0.0;

void fragment(){
	vec3 scene = texture(scene_color, SCREEN_UV).rgb;
	float luma = dot(scene,vec3(0.299,0.587,0.114));
	vec2 edge = abs(SCREEN_UV * 2.0 - 1.0);
	float rim = smoothstep(0.36,1.2,max(edge.x,edge.y));
	vec3 muted = mix(vec3(luma)*vec3(0.83,0.79,0.76),vec3(0.25,0.10,0.10),0.62*rim);
	COLOR = vec4(mix(scene,muted,strength)*(1.0-blackout),1.0);
}
