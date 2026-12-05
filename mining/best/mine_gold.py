# Fast gold farm from treasure maps. Same code as progress_achievement/36_big_treasure, plus the
# leaderboard goal and jump(Unlocks.Treasure_Map) on the first round (it works once per run), which
# lands right above the basalt instead of digging down from the surface.
# How it works, following the treasure map scripts in Semy0nBu/the-farmer-was-replaced
# (scripts/dlc/treasure_maps.py) and tmosest/TheFarmerWasReplaced (treasure_luz.py):
# a treasure map lies under a layer of Grounds.Basalt. measure() on basalt gives the map's (x, y),
# and measure() on the map gives the path as letters: N, E, S, W to move, D to dig down. The path
# starts with D, which is the dig into the map that starts the hunt. The drone has to stay on the
# path the whole way, and a chest (Entities.Underground_Treasure) at the end gives gold.
# Only one column may be dug before the hunt: digging other columns breaks the path.
#
# Each round, until the goal:
#   1. The farm is shrunk to 5x5 with set_world_size(5), so the map is never far away.
#   2. Helper drones dig the starting column together down to z -66, then the main drone digs on
#      to the basalt, reads the map position, walks there, and digs down to the map.
#   3. It follows the path and harvests the chest, then the farm is cleared for the next round.
# Every round is written to output.txt.
# Stops after finding 115,000 more gold, the goal of the Treasure_Map leaderboard, which starts with
# none (an 8x8 farm with a single drone and lots of treasure maps).
goal = num_items(Items.Gold) + 115000
set_world_size(5)
n = get_world_size()

# True cuts the dead ends out of the path before walking it (see without_loops).
CUT = True
LETTER = {"N": North, "S": South, "E": East, "W": West}

def goto(x, y):
	dx = (x - get_pos_x()) % n
	if dx > n // 2:
		for i in range(n - dx):
			move(West)
	else:
		for i in range(dx):
			move(East)
	dy = (y - get_pos_y()) % n
	if dy > n // 2:
		for i in range(n - dy):
			move(South)
	else:
		for i in range(dy):
			move(North)

# Helpers all dig the same column, down to a depth that is still above the basalt.
def dig_to(z, x, y):
	change_hat(Hats.Mining_Hat)
	goto(x, y)
	while get_pos_z() > z and get_ground_type() != Grounds.Basalt and get_ground_type() != Grounds.Bedrock:
		dig()
	return 0

def dig_until(ground, limit):
	k = 0
	while get_ground_type() != ground and get_ground_type() != Grounds.Bedrock and k < limit:
		dig()
		k += 1
	return get_ground_type() == ground

# Cuts the dead ends out of the path, the way tmosest's sans_boucles does: walk the letters while
# keeping a stack of positions. When the path comes back to a position already on the stack, pop
# back to it. Positions wrap around the farm edges. The drone then never steps on a block twice.
def without_loops(path):
	x = 0
	y = 0
	z = 0
	spots = [(0, 0, 0)]
	steps = []
	where = {}
	where[(0, 0, 0)] = 0
	for c in path:
		if c == "N":
			y += 1
		elif c == "S":
			y -= 1
		elif c == "E":
			x += 1
		elif c == "W":
			x -= 1
		else:
			z += 1
		pt = (x % n, y % n, z)
		k = -1
		if pt in where:
			k = where[pt]
		if k >= 0 and k < len(spots) and spots[k] == pt:
			while len(spots) > k + 1:
				spots.pop()
				steps.pop()
		else:
			steps.append(c)
			spots.append(pt)
			where[pt] = len(spots) - 1
	return steps

def one_round():
	change_hat(Hats.Mining_Hat)
	x0 = get_pos_x()
	y0 = get_pos_y()
	helpers = []
	for i in range(max_drones() - 1):
		dr = spawn_drone(dig_to, -66, x0, y0)
		if dr != None:
			helpers.append(dr)
	dig_to(-66, x0, y0)
	for dr in helpers:
		wait_for(dr)
	if not dig_until(Grounds.Basalt, 400):
		quick_print("  no basalt found")
		return 0
	pos = measure()
	quick_print("  basalt at z", get_pos_z(), "map at", pos[0], pos[1])
	goto(pos[0], pos[1])
	if not dig_until(Grounds.Treasure_Map, 400):
		quick_print("  no map under the basalt, ground", get_ground_type(), "z", get_pos_z())
		return 0
	path = measure()
	route = path
	if CUT:
		route = without_loops(path)
	quick_print("  map path", len(path), "letters, walking", len(route))
	if route[0] != "D":
		dig()
	for i in range(len(route)):
		c = route[i]
		if c == "D":
			dig()
		else:
			move(LETTER[c])
	gold = num_items(Items.Gold)
	if get_entity_type() == Entities.Underground_Treasure:
		harvest()
		quick_print("  treasure found, gold gained", num_items(Items.Gold) - gold)
		return 1
	quick_print("  no treasure at the end, ground", get_ground_type(), "z", get_pos_z(), "entity", get_entity_type())
	return 0

rounds = 0
total = 0
while num_items(Items.Gold) < goal:
	clear()
	rounds += 1
	if rounds == 1:
		jump(Unlocks.Treasure_Map)
	total += one_round()
	quick_print("round", rounds, "treasures so far", total)
