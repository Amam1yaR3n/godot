extends Resource

## World x, world y, and tile index in the shared place-icon atlas.
@export var locations: PackedVector3Array

## Legend entries in atlas tile order.
@export var icon_groups: PackedStringArray
@export var icon_labels: PackedStringArray

## Storefront name and street or district in the same order as locations.
@export var place_names: PackedStringArray
@export var place_areas: PackedStringArray
