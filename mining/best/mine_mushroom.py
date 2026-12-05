# Fast mushroom farm, ported from tmosest/TheFarmerWasReplaced (mushroom_faster.py), which comes from
# a Steam discussion: https://steamcommunity.com/app/2060160/discussions/0/570428419877172841/
#
# Mushroom blocks of the same type (measure() gives 0 to 5) are harvested when one lands on the other.
# push(direction) slides the mushroom under the drone sideways, and it falls if the column it moves
# into is lower. Runs until the goal:
#   1. jump(Unlocks.Mushrooms) lands right above a mushroom stratum (it works once per run).
#      Every drone takes rows and digs each tile down to the top of the stratum.
#   2. A couple of tiles are dug out, to leave gaps for blocks to slide into.
#   3. Every drone sweeps its rows. On each tile, while a neighbor that can take a push has the same
#      type on top, the block is pushed onto it and both are harvested. Otherwise the block is pushed
#      into a free neighbor, so the blocks keep moving and new pairs keep forming. Sweeps repeat
#      until a sweep finds only a few pairs.
#   4. Every tile digs through what's left and down to the next stratum, and it starts again.
#      When too few tiles find one, the farm is cleared and every tile digs down from the surface.
# Every stratum's harvest goes to output.txt.
SACRIFICE = 2
# Stops after harvesting 240,000 more mushrooms, the goal of the Mushrooms leaderboard,
# which starts with none (30,000 on Mushrooms_Single, which has a single drone).
goal = num_items(Items.Mushroom) + 30000
if max_drones() > 1:
	goal = num_items(Items.Mushroom) + 240000
n = get_world_size()
dirs = [East, West, North, South]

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

def to_mushroom():
	k = 0
	while get_ground_type() != Grounds.Mushroom and k < 12:
		dig()
		k += 1
	return get_ground_type() == Grounds.Mushroom

# Runs f(row, arg) for rows a to b - 1, splitting the rows in half onto new drones while it can,
# and adds up what the calls return.
def split(f, a, b, arg):
	kids = []
	while b - a > 1:
		mid = (a + b) // 2
		h = spawn_drone(split, f, mid, b, arg)
		if h == None:
			break
		kids.append(h)
		b = mid
	total = 0
	for row in range(a, b):
		total += f(row, arg)
	for h in kids:
		total += wait_for(h)
	return total

def flatten(y, arg):
	change_hat(Hats.Mining_Hat)
	for x in range(n):
		goto(x, y)
		to_mushroom()
	return 0

# Digs through what's left of this stratum and down to the next one, at most `limit` blocks per tile.
# arg is [zc, limit]. Returns how many tiles of the row found a mushroom.
def descend(y, arg):
	change_hat(Hats.Mining_Hat)
	zc = arg[0]
	limit = arg[1]
	found = 0
	for x in range(n):
		goto(x, y)
		while get_ground_type() == Grounds.Mushroom and get_pos_z() > zc - 10:
			dig()
		k = 0
		while get_ground_type() != Grounds.Mushroom and k < limit:
			dig()
			k += 1
		if get_ground_type() == Grounds.Mushroom:
			found += 1
	return found

def visit(turn):
	pairs = 0
	moved = True
	while moved and get_ground_type() == Grounds.Mushroom:
		moved = False
		t = measure()
		for d in dirs:
			if can_push(d) and get_ground_type(d) == Grounds.Mushroom and measure(d) == t:
				push(d)
				pairs += 1
				moved = True
				break
	if get_ground_type() == Grounds.Mushroom:
		for k in range(4):
			d = dirs[(get_pos_x() + get_pos_y() + turn + k) % 4]
			if can_push(d):
				push(d)
				break
	return pairs

def sweep(y, turn):
	pairs = 0
	for x in range(n):
		goto(x, y)
		pairs += visit(turn)
	return pairs

clear()
jump(Unlocks.Mushrooms)
to_mushroom()
split(flatten, 0, n, 0)
stratum = 1
while num_items(Items.Mushroom) < goal:
	zc = get_pos_z()
	start = num_items(Items.Mushroom)
	for i in range(SACRIFICE):
		goto((i * n) // SACRIFICE, (i * n) // SACRIFICE)
		dig()
	turn = 0
	pairs = 3
	while (pairs > 2 or turn < 3) and num_items(Items.Mushroom) < goal:
		pairs = split(sweep, 0, n, turn)
		turn += 1
	quick_print("stratum", stratum, "mushrooms gained", num_items(Items.Mushroom) - start, "total", num_items(Items.Mushroom))
	if split(descend, 0, n, [zc, 300]) < n * n // 2:
		# Too few mushrooms below: start again on a fresh farm. jump() only works once per run,
		# so this time every tile digs down from the surface to the first stratum.
		quick_print("too few mushrooms below, starting over from the surface")
		clear()
		split(descend, 0, n, [0, 1000])
	goto(0, 0)
	stratum += 1
