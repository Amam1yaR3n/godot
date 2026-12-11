extends RefCounted


static func from_index(index: int) -> int:
	# WebKit supplies uint32 touch IDs. Godot exposes the same bits as int32.
	# Widen before storing so negative mouse and idle sentinels stay distinct.
	return index & 0xffffffff
