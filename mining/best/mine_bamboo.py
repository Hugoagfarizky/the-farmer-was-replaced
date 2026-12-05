# Fast bamboo farm. Same code as progress_achievement/48_big_bamboo_farmer, plus the leaderboard goal.
# Ported from tmosest/TheFarmerWasReplaced (bamboo.py, bamboo_parallel). Bamboo grows 1 block per
# second but stops at each fruit until it is plucked, and harvesting pays the square of the pieces cut.
# Every column has its own drone, walking north until the goal over bamboo planted on a checkerboard.
# Planting bamboo costs rice, so keep a rice stock (47_big_rice_farmer).
def LOG():
	pass

# Stops after harvesting 500,000,000 more bamboo, the goal of the Bamboo leaderboard,
# which starts with none (25,000,000 on Bamboo_Single, which has a single drone).
goal = num_items(Items.Bamboo) + 25000000
if max_drones() > 1:
	goal = num_items(Items.Bamboo) + 500000000
n = get_world_size()
heights = {}

# One tile: till it, keep bamboo on a checkerboard, and remember each plant's next fruit height.
# When a plant reports the same height twice it has stopped growing (its fruit is plucked but no new
# one is coming), so its height is set to 1: the drone then flies into it at height 1 and harvests
# everything above the base. The base stays, so the plant regrows without replanting.
def bamboo_cell(x, y):
	global heights
	if get_ground_type() != Grounds.Soil:
		till()
	if get_entity_type() != Entities.Bamboo:
		if (x % 2 == 0 and y % 2 == 0) or (x % 2 == 1 and y % 2 == 1):
			plant(Entities.Bamboo)
	if get_entity_type() == Entities.Bamboo:
		h = measure()
		# measure() gives None once the plant has no fruit left to grow.
		if h == None:
			h = 1
		previous = 0
		if (x, y) in heights:
			previous = heights[(x, y)]
		if h == previous:
			h = 1
		heights[(x, y)] = h
	# The drone only walks north in its own column, wrapping from the top row back to row 0.
	# (tmosest's version stepped one column east at the wrap, which only fits a snake walk.)
	up_y = (y + 1) % n
	# Hover at the next plant's fruit height before moving into it, so the move plucks the fruit
	# (or harvests everything above the base when its height was set to 1).
	if (x, up_y) in heights:
		hover(heights[(x, up_y)])

def bamboo_column():
	while num_items(Items.Bamboo) < goal:
		bamboo_cell(get_pos_x(), get_pos_y())
		move(North)
		LOG()
	return True

clear()
hover(15)
helpers = []
for i in range(n - 1):
	dr = spawn_drone(bamboo_column)
	if dr:
		helpers.append(dr)
		move(East)
bamboo_column()
for dr in helpers:
	wait_for(dr)
