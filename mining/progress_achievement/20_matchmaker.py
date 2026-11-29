# Achievement: Matchmaker (match up 95% of mushrooms in a stratum).
# Ported from Semy0nBu/the-farmer-was-replaced (scripts/dlc/mushrooms.py), which plans every match
# instead of pushing blocks around at random, so almost no mushroom is wasted.
#
# Mushroom blocks of the same type (measure() gives 0 to 5) are harvested when one lands on the other.
# Digging a mushroom gives nothing, and a dug mushroom counts as unmatched. Until you stop it:
#   1. jump(Unlocks.Mushrooms) lands right above a mushroom stratum (it works once per run). On later
#      rounds the drone digs down from the surface instead.
#   2. The farm is split into 4x8 tiles, one drone each. A drone uncovers its tile down to the stratum
#      and records each column's top type and height.
#   3. For each type that shows up at least twice, it takes the nearest pair and pushes the higher
#      block toward the lower one, one tile at a time. Before each push it digs the next column, or
#      fills it with dirt, until that column's top is one level below the block, so the block slides
#      across at the same height. The partner is lower, so the last push drops the block onto it and
#      both are harvested. The blocks under them show up for the next match.
#      When both blocks are at the same height, the partner is first pushed aside into a column two
#      levels lower, so it ends up one level below.
#   4. Once no tile has a pair left, the farm is cleared and a new stratum is tried.
# Every round's harvest goes to output.txt.
ds = [North, East, South, West]
xs = [0, 1, 0, -1]
ys = [1, 0, -1, 0]
# Only mushroom blocks at most WINDOW levels below the top of the stratum are tracked and matched.
WINDOW = 4

def go_to(x, y, size):
	dis = (x - get_pos_x()) % size
	dir = East
	if dis > size / 2:
		dis = size - dis
		dir = West
	for step in range(dis):
		if not move(dir):
			return False
	dis = (y - get_pos_y()) % size
	dir = North
	if dis > size / 2:
		dis = size - dis
		dir = South
	for step in range(dis):
		if not move(dir):
			return False
	return True

def dig_one():
	if get_ground_type() == Grounds.Bedrock:
		return False
	for attempt in range(64):
		if dig():
			return True
	return False

# Runs task(arg, size) for every arg, split across as many drones as possible, and returns the results.
def fork_jobs(task, args, size, cnt):
	res = []
	if cnt < 2:
		for arg in args:
			res.append(task(arg, size))
		return res
	left_cnt = cnt // 2
	cut = len(args) * left_cnt // cnt
	left = []
	right = []
	for i in range(len(args)):
		if i < cut:
			left.append(args[i])
		else:
			right.append(args[i])
	job = spawn_drone(fork_jobs, task, right, size, cnt - left_cnt)
	left = fork_jobs(task, left, size, left_cnt)
	if job == None:
		right = fork_jobs(task, right, size, cnt - left_cnt)
	else:
		right = wait_for(job)
	for part in right:
		left.append(part)
	return left

def parallel(task, args, size):
	if len(args) == 0:
		return []
	cnt = max_drones()
	if cnt > len(args):
		cnt = len(args)
	return fork_jobs(task, args, size, cnt)

def seek_mushroom(size):
	for step in range(1024):
		if get_ground_type() == Grounds.Bedrock:
			return False
		if get_ground_type() == Grounds.Mushroom:
			return True
		if get_ground_type() == Grounds.Limestone:
			if not move(East):
				return False
		elif not dig_one():
			return False
	return get_ground_type() == Grounds.Mushroom

# a[i] is the top type of tile column i (-1 when it isn't a mushroom), zs[i] its height,
# cnt[t] how many columns show type t on top.
def remember(a, zs, cnt, index, kind, z):
	old = a[index]
	if old != kind:
		if old >= 0:
			cnt[old] -= 1
		if kind >= 0:
			cnt[kind] += 1
		a[index] = kind
	zs[index] = z

# Records the column under the drone and its four neighbors.
def snapshot(a, zs, cnt, ox, oy, width, height, floor):
	x = get_pos_x() - ox
	y = get_pos_y() - oy
	for side in range(5):
		tx = x
		ty = y
		dir = None
		if side < 4:
			tx += xs[side]
			ty += ys[side]
			dir = ds[side]
		if tx < 0 or tx >= width or ty < 0 or ty >= height:
			continue
		kind = -1
		z = get_pos_z(dir)
		if z >= floor and get_ground_type(dir) == Grounds.Mushroom:
			value = measure(dir)
			if value != None:
				kind = value
		remember(a, zs, cnt, ty * width + tx, kind, z)

def go(index, ox, oy, width, size):
	return go_to(ox + index % width, oy + index // width, size)

# Brings the top of the column under the drone to height z, digging it down or filling it with dirt.
def prepare(z, a, zs, cnt, ox, oy, width, height, floor, size):
	for step in range(128):
		here = get_pos_z()
		if here == z:
			snapshot(a, zs, cnt, ox, oy, width, height, floor)
			return True
		if here > z:
			if not dig_one():
				return False
		else:
			if not place(Grounds.Dirt):
				return False
	return False

# When both blocks of a pair sit at the same height, the target is first pushed one step aside into
# a column 2 lower, so the source can then fall onto it. Returns the target's new index, -2 when that
# push already made the match, or -1 when it failed.
def fixture(source, target, a, zs, cnt, ox, oy, width, height, floor, size):
	x = target % width
	y = target // width
	z = zs[target]
	best = -1
	cost = 100000
	for way in range(4):
		tx = x + xs[way]
		ty = y + ys[way]
		if tx < 0 or tx >= width or ty < 0 or ty >= height:
			continue
		index = ty * width + tx
		if index == source:
			continue
		value = abs(tx - source % width) + abs(ty - source // width)
		if a[index] >= 0:
			value += 3
		if zs[index] > z - 2:
			value += zs[index] - z + 2
		if value < cost:
			best = way
			cost = value
	if best < 0:
		return -1
	index = (y + ys[best]) * width + x + xs[best]
	if not go(index, ox, oy, width, size) or not prepare(z - 2, a, zs, cnt, ox, oy, width, height, floor, size):
		return -1
	if not go(target, ox, oy, width, size):
		return -1
	kind = a[target]
	if get_ground_type() != Grounds.Mushroom or measure() != kind or get_pos_z() != z:
		snapshot(a, zs, cnt, ox, oy, width, height, floor)
		return -1
	if not push(ds[best]):
		snapshot(a, zs, cnt, ox, oy, width, height, floor)
		return -1
	snapshot(a, zs, cnt, ox, oy, width, height, floor)
	if not move(ds[best]):
		return -1
	snapshot(a, zs, cnt, ox, oy, width, height, floor)
	if a[index] != kind or get_pos_z() != z - 1:
		return -2
	return index

# Walks the source block to the target one push at a time, each push dropping it one level.
def match(source, target, a, zs, cnt, ox, oy, width, height, floor, size):
	if not go(target, ox, oy, width, size):
		return False
	snapshot(a, zs, cnt, ox, oy, width, height, floor)
	kind = a[source]
	if kind < 0 or a[target] != kind:
		return False
	if zs[source] < zs[target]:
		old = source
		source = target
		target = old
		if not go(target, ox, oy, width, size):
			return False
		snapshot(a, zs, cnt, ox, oy, width, height, floor)
	if zs[source] == zs[target]:
		target = fixture(source, target, a, zs, cnt, ox, oy, width, height, floor, size)
		if target == -2:
			return True
		if target < 0:
			return False
	if not go(source, ox, oy, width, size):
		return False
	snapshot(a, zs, cnt, ox, oy, width, height, floor)
	if a[source] != kind:
		return False
	z = get_pos_z()
	for step in range(width + height + 2):
		x = get_pos_x() - ox
		y = get_pos_y() - oy
		tx = target % width
		ty = target // width
		way = 0
		if x < tx:
			way = 1
		elif x > tx:
			way = 3
		elif y > ty:
			way = 2
		elif y == ty:
			return False
		next = (y + ys[way]) * width + x + xs[way]
		if next != target:
			if not go(next, ox, oy, width, size) or not prepare(z - 1, a, zs, cnt, ox, oy, width, height, floor, size):
				return False
			if not go(y * width + x, ox, oy, width, size):
				return False
		else:
			if get_ground_type(ds[way]) != Grounds.Mushroom or measure(ds[way]) != kind or get_pos_z(ds[way]) >= z:
				return False
		if get_ground_type() != Grounds.Mushroom or measure() != kind or get_pos_z() != z:
			snapshot(a, zs, cnt, ox, oy, width, height, floor)
			return False
		if not push(ds[way]):
			snapshot(a, zs, cnt, ox, oy, width, height, floor)
			return False
		snapshot(a, zs, cnt, ox, oy, width, height, floor)
		if not move(ds[way]):
			return False
		snapshot(a, zs, cnt, ox, oy, width, height, floor)
		if get_ground_type() != Grounds.Mushroom or measure() != kind or get_pos_z() != z:
			return True
	return False

# One drone's tile: uncover it, then keep matching the nearest same-type pairs until none are left.
def tile(arg, size):
	change_hat(Hats.Mining_Hat)
	ox = arg[0]
	oy = arg[1]
	width = arg[2]
	height = arg[3]
	depth = arg[4]
	floor = depth - WINDOW
	a = []
	zs = []
	cnt = [0, 0, 0, 0, 0, 0]
	for cell in range(width * height):
		a.append(-1)
		zs.append(0)
	for y in range(height):
		for step in range(width):
			x = step
			if y % 2 == 1:
				x = width - 1 - step
			if not go(y * width + x, ox, oy, width, size):
				return False
			while get_pos_z() >= depth and get_ground_type() != Grounds.Mushroom:
				if not dig_one():
					return False
			snapshot(a, zs, cnt, ox, oy, width, height, floor)
	used = set()
	for attempt in range(width * height * 3):
		px = get_pos_x() - ox
		py = get_pos_y() - oy
		source = -1
		near = width + height + 1
		for cell in range(len(a)):
			kind = a[cell]
			if kind < 0 or cnt[kind] < 2:
				continue
			dis = abs(cell % width - px) + abs(cell // width - py)
			if dis < near:
				source = cell
				near = dis
		if source < 0:
			return True
		kind = a[source]
		target = -1
		near = width + height + 1
		for cell in range(len(a)):
			if cell == source or a[cell] != kind or (source, cell, kind, zs[source], zs[cell]) in used:
				continue
			dis = abs(cell % width - source % width) + abs(cell // width - source // width)
			if dis < near:
				target = cell
				near = dis
		if target < 0:
			remember(a, zs, cnt, source, -1, zs[source])
			continue
		used.add((source, target, kind, zs[source], zs[target]))
		match(source, target, a, zs, cnt, ox, oy, width, height, floor, size)
	return True

size = get_world_size()
rounds = 0
clear()
change_hat(Hats.Mining_Hat)
jump(Unlocks.Mushrooms)
while True:
	rounds += 1
	start = num_items(Items.Mushroom)
	if seek_mushroom(size):
		depth = get_pos_z()
		args = []
		for y in range(0, size, 8):
			for x in range(0, size, 4):
				args.append((x, y, min(4, size - x), min(8, size - y), depth))
		parallel(tile, args, size)
	quick_print("round", rounds, "mushrooms gained", num_items(Items.Mushroom) - start)
	clear()
	change_hat(Hats.Mining_Hat)
