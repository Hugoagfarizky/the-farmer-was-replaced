# Achievement: Not Muchroom (try and fail to push a mushroom).
# A push fails when another block is in the way. When the drone digs down onto the mushroom stratum,
# its last dig also removes the four neighboring blocks at that level, so the neighbors are mushroom
# blocks at the same height as the one under the drone. Pushing sideways into them fails.
# One drone digs down to the mushroom stratum and keeps trying to push in every direction until you stop it.
clear()
change_hat(Hats.Mining_Hat)
dirs = [North, East, South, West]
while True:
	if get_ground_type() != Grounds.Mushroom:
		dig()
	else:
		for dr in dirs:
			push(dr)
