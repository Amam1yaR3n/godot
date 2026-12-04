extends RefCounted
## Map-plane motion and the independent height above that plane, in game pixels.
const STEP := 1.0 / 60.0
const GRAVITY := 620.0
const FIRST_FLIGHT := 0.60
const THROW_RANGE := 192.0

var ground: Vector2
var velocity: Vector2
var height: float
var rise: float


func launch(start: Vector2, lift: float, target: Vector2, dropped: bool) -> void:
	ground = start
	height = lift
	velocity = Vector2.ZERO if dropped else (target - start).limit_length(THROW_RANGE) / FIRST_FLIGHT
	rise = 0.0 if dropped else GRAVITY * FIRST_FLIGHT * 0.5 - lift / FIRST_FLIGHT


func projected() -> Vector2:
	return ground + Vector2.UP * height


func height_after(seconds: float) -> float:
	return height + rise * seconds - 0.5 * GRAVITY * seconds * seconds


func projected_after(seconds: float) -> Vector2:
	return ground + velocity * seconds + Vector2.UP * maxf(0.0, height_after(seconds))


func settled() -> bool:
	return height == 0.0 and rise == 0.0 and velocity.is_zero_approx()


func advance(probe: PhysicsBody2D, hit: KinematicCollision2D) -> void:
	var rolling := height == 0.0 and rise == 0.0
	if not velocity.is_zero_approx():
		var travel := velocity * STEP
		if probe.test_move(Transform2D(0.0, ground), travel, hit, 0.05):
			ground += hit.get_travel()
			var normal := hit.get_normal()
			if velocity.dot(normal) < 0.0:
				velocity = velocity.slide(normal) * 0.83 - velocity.project(normal) * 0.56
		else:
			ground += travel
	if rolling:
		velocity = velocity.move_toward(Vector2.ZERO, 135.0 * STEP)
		return
	height = height_after(STEP)
	rise -= GRAVITY * STEP
	if height <= 0.0 and rise < 0.0:
		# Spend the remainder of this tick on the rebound after the floor contact.
		var after_contact := minf(STEP, height / rise)
		rise = -(rise + GRAVITY * after_contact) * 0.43
		velocity *= 0.64
		if rise < 16.0:
			rise = 0.0
			height = 0.0
		else:
			height = rise * after_contact
			rise -= GRAVITY * after_contact
