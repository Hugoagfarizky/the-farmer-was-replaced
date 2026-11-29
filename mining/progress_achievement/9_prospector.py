# Achievement: Prospector (use prospecting 1,000 times).
# prospect_iron() costs 1 coal and returns the direction (North, East, South or West) of one step
# toward the closest iron ore, counting each dig down as a step too. It returns None when the iron is
# straight below the drone, when there is no iron in range, or when there is no coal to pay for it.
# One drone keeps prospecting and mining iron until you stop it, and every call counts:
#   - iron or coal under the drone: dig it, to collect it.
#   - iron in one of the four neighboring tiles: move onto it, no prospecting needed.
#   - otherwise, with coal: prospect and take the step it gives. None means dig down.
#   - otherwise, without coal: just dig down, checking the neighbors on the way.
clear()
change_hat(Hats.Mining_Hat)
dirs = [North, East, South, West]

def iron_next_to():
	for dr in dirs:
		if get_ground_type(dr) == Grounds.Iron:
			return dr
	return None

while True:
	g = get_ground_type()
	if g == Grounds.Iron or g == Grounds.Coal:
		dig()
	else:
		dr = iron_next_to()
		if dr == None and num_items(Items.Coal) > 0:
			dr = prospect_iron()
		if dr == None:
			dig()
		else:
			move(dr)
