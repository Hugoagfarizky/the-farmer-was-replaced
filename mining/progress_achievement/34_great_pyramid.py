# Achievement: Great Pyramid (find and restore a pyramid with a 29x29 base).
# Same code as 31_pyramid, but it only restores pyramids with a side of 29 or more.
# A 29x29 pyramid is 15 layers tall, so a round is skipped right after the foundation is found
# when no shaft reaches 11 layers above it, and again after measuring when the side is under 29.
# Leave it running until a big one turns up. Every round is written to output.txt.
# Pyramids are sand on a square limestone foundation with an odd side: a full layer the size of the
# foundation, then layers 2 smaller each time up to a single block. They are found eroded, with holes.
# Filling every hole restores the pyramid: it disappears and a big sunflower grows in the middle,
# which gives power. Sand has to sit on limestone or on a full 3x3 of sand, so holes are filled
# bottom layer first. Each round, until you stop it:
#   1. All drones dig shafts on a 4x4 grid, 25 levels at a time, until one reaches sand or limestone.
#   2. Dig there down to the limestone to learn the foundation height.
#   3. Dig every shaft down to that height and level the rest, never digging sand or limestone.
#   4. Scan for sand and limestone, keep the piece touching the first hit, and work out its size and
#      center from its highest tiles.
#   5. Count exactly which blocks are missing and place only those, bottom layer first,
#      with every drone filling part of each layer.
#   6. Harvest the sunflower, clear the farm, and start the next round.
# Every round is written to output.txt.
FILL = Grounds.Sand

n = get_world_size()
d = max_drones()
if d > n:
	d = n
h = n // d

def band_rows(k):
	if d == 1:
		return n
	if k == d - 1:
		return n - h * (d - 1)
	return h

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

def is_pyr(g):
	return g == Grounds.Sand or g == Grounds.Limestone

def star(x, y):
	return (x % n + 2 * (y % n)) % 5 == 0

def is_center(x, y):
	if star(x, y):
		return True
	if star(x + 1, y) or star(x - 1, y) or star(x, y + 1) or star(x, y - 1):
		return False
	return True

# Runs task(k, arg) on every drone k at once and joins the lists they return.
def run_all(task, arg):
	drones = []
	for k in range(1, d):
		dr = spawn_drone(task, k, arg)
		if dr != None:
			drones.append(dr)
	out = task(0, arg)
	for dr in drones:
		res = wait_for(dr)
		for v in res:
			out.append(v)
	return out

# Shafts on a 4x4 grid, dug straight down until they reach sand or limestone, or the depth zstop.
# Returns the tiles that reached sand or limestone.
def shaft_step(k, zstop):
	change_hat(Hats.Mining_Hat)
	hits = []
	spot = 0
	for y in range(0, n, 4):
		for x in range(0, n, 4):
			if spot % d == k:
				goto(x, y)
				g = get_ground_type()
				while not is_pyr(g) and g != Grounds.Bedrock and get_pos_z() > zstop:
					dig()
					g = get_ground_type()
				if is_pyr(g):
					hits.append(y * n + x)
					hits.append(get_pos_z())
			spot += 1
	return hits

# Levels the drone's band down to the foundation height zf without touching sand or limestone.
# First only plus-pattern centers dig, then every tile digs, so nothing is left standing.
def level(k, zf):
	change_hat(Hats.Mining_Hat)
	rows = band_rows(k)
	goto(0, k * h)
	for stage in range(2):
		dug = 1
		while dug > 0:
			dug = 0
			for r in range(rows):
				for i in range(n):
					g = get_ground_type()
					if not is_pyr(g) and g != Grounds.Bedrock and get_pos_z() > zf:
						if stage == 1 or is_center(get_pos_x(), get_pos_y()):
							dig()
							dug += 1
					move(East)
				move(North)
			for r in range(rows):
				move(South)
	return []

# Returns [tile, height] pairs for every sand or limestone tile in the drone's band.
def scan(k, zf):
	rows = band_rows(k)
	goto(0, k * h)
	out = []
	for r in range(rows):
		for i in range(n):
			if is_pyr(get_ground_type()) and get_pos_z() >= zf:
				out.append(get_pos_y() * n + get_pos_x())
				out.append(get_pos_z())
			move(East)
		move(North)
	return out

def offset(a, b):
	return (a - b + n // 2) % n - n // 2

# Places one FILL block on each tile in `tiles`, and returns the tiles where place() failed.
def place_tiles(tiles):
	failed = []
	for t in tiles:
		goto(t % n, t // n)
		if not place(FILL):
			failed.append(t)
	return failed

# Splits the tiles into one chunk per drone and places them all at once.
def place_batch(tiles):
	if len(tiles) == 0:
		return
	chunk = (len(tiles) + d - 1) // d
	drones = []
	mine = []
	k = 0
	while k < len(tiles):
		stop = k + chunk
		if stop > len(tiles):
			stop = len(tiles)
		part = []
		for t in range(k, stop):
			part.append(tiles[t])
		if k == 0:
			mine = part
		else:
			dr = spawn_drone(place_tiles, part)
			if dr == None:
				for t in part:
					mine.append(t)
			else:
				drones.append(dr)
		k += chunk
	failed = place_tiles(mine)
	for dr in drones:
		for t in wait_for(dr):
			failed.append(t)
	if len(failed) > 0:
		quick_print("  place failed on", len(failed), "tiles, first at", failed[0] % n, failed[0] // n, "ground", get_ground_type())

# Checks every tile of the pyramid square against a complete pyramid. arg is [cx, cy, levels, zf].
# Returns [tile, height, target] for each tile that doesn't match.
def verify(k, arg):
	cx = arg[0]
	cy = arg[1]
	levels = arg[2]
	zf = arg[3]
	out = []
	spot = 0
	for dy in range(-(levels - 1), levels):
		for dx in range(-(levels - 1), levels):
			if spot % d == k:
				goto((cx + dx) % n, (cy + dy) % n)
				r = dx
				if r < 0:
					r = -r
				ry = dy
				if ry < 0:
					ry = -ry
				if ry > r:
					r = ry
				need = zf + levels - r
				if get_pos_z() != need:
					out.append(get_pos_y() * n + get_pos_x())
					out.append(get_pos_z())
					out.append(need)
			spot += 1
	return out

# One round: find a pyramid, expose it, fill its holes, and harvest the sunflower.
# Returns the side length of the pyramid, or 0 when none was restored.
def one_pyramid():
	zstop = 0
	hits = []
	while len(hits) == 0:
		zstop -= 25
		if zstop < -3000:
			quick_print("  no pyramid down to -3000")
			return 0
		hits = run_all(shaft_step, zstop)
	# Start from the highest hit, which is the one nearest the peak.
	h0 = hits[0]
	peak = hits[1]
	k = 2
	while k < len(hits):
		if hits[k + 1] > peak:
			h0 = hits[k]
			peak = hits[k + 1]
		k += 2
	hx = h0 % n
	hy = h0 // n
	goto(hx, hy)
	while get_ground_type() != Grounds.Limestone and get_ground_type() != Grounds.Bedrock:
		dig()
	zf = get_pos_z()
	quick_print("  pyramid found at", hx, hy, "foundation z", zf, "highest shaft", peak - zf, "above it")
	# A 29x29 pyramid is 15 layers tall, and shafts 4 apart always land within 2 tiles of its peak,
	# where an intact pyramid is still 13 layers tall. Erosion can wear a couple more layers off the
	# tile a shaft hits, so the cut is 11, to never skip a real 29x29 pyramid.
	if peak - zf < 11:
		quick_print("  too low to be 29x29, skipping this pyramid")
		return 0

	run_all(shaft_step, zf)
	run_all(level, zf)
	pairs = run_all(scan, zf)
	height = {}
	k = 0
	while k < len(pairs):
		height[pairs[k]] = pairs[k + 1]
		k += 2

	# Keep only the pyramid that touches the first hit.
	part = [h0]
	inside = set()
	inside.add(h0)
	k = 0
	while k < len(part):
		t = part[k]
		x = t % n
		y = t // n
		for nb in [((x + 1) % n) + y * n, ((x - 1) % n) + y * n, x + ((y + 1) % n) * n, x + ((y - 1) % n) * n]:
			if nb in height and not (nb in inside):
				inside.add(nb)
				part.append(nb)
		k += 1
	# The outer edge can run into other sand or limestone, so the pyramid is fitted from its top:
	# the highest tiles. With the peak there, the top is one tile. With the peak worn away, the top is a
	# square of s tiles, and the peak was (s - 1) / 2 layers higher. Its middle is the pyramid's middle.
	top = zf
	for t in part:
		if height[t] > top:
			top = height[t]
	minx = n
	maxx = -n
	miny = n
	maxy = -n
	count = 0
	for t in part:
		if height[t] == top:
			count += 1
			ox = offset(t % n, hx)
			oy = offset(t // n, hy)
			if ox < minx:
				minx = ox
			if ox > maxx:
				maxx = ox
			if oy < miny:
				miny = oy
			if oy > maxy:
				maxy = oy
	s = maxx - minx + 1
	if maxy - miny + 1 > s:
		s = maxy - miny + 1
	cx = (hx + (minx + maxx) // 2) % n
	cy = (hy + (miny + maxy) // 2) % n
	guess_side = 2 * (top - zf + (s - 1) // 2) - 1
	# The top only gives a point inside the pyramid. Like Semy0nBu/the-farmer-was-replaced
	# (scripts/dlc/pyramids.py), walk from there along x and y while the tiles are still sand or
	# limestone. Those two runs through the middle give the foundation's exact width and position.
	east = 0
	while east < n and (((cx + east + 1) % n) + cy * n) in height:
		east += 1
	west = 0
	while west + east < n - 1 and (((cx - west - 1) % n) + cy * n) in height:
		west += 1
	north = 0
	while north < n and (cx + ((cy + north + 1) % n) * n) in height:
		north += 1
	south = 0
	while south + north < n - 1 and (cx + ((cy - south - 1) % n) * n) in height:
		south += 1
	wide = east + west + 1
	tall = north + south + 1
	quick_print("  top z", top, "top tiles", count, "top width", s, "guess side", guess_side, "walk", wide, "x", tall)
	if wide != tall or wide % 2 == 0 or wide >= n:
		quick_print("  the walk doesn't give an odd square, skipping this pyramid")
		return 0
	side = wide
	if side < 29:
		quick_print("  side", side, "is smaller than 29, skipping this pyramid")
		return 0
	levels = (side + 1) // 2
	cx = (cx - west + side // 2) % n
	cy = (cy - south + side // 2) % n
	quick_print("  pyramid side", side, "center", cx, cy)

	# Work out exactly which blocks are missing, then place only those, bottom layer first.
	missing = 0
	for dy in range(-(levels - 1), levels):
		for dx in range(-(levels - 1), levels):
			r = dx
			if r < 0:
				r = -r
			ry = dy
			if ry < 0:
				ry = -ry
			if ry > r:
				r = ry
			t = ((cy + dy) % n) * n + (cx + dx) % n
			have = zf
			if t in height:
				have = height[t]
			need = zf + levels - r
			if need > have:
				missing += need - have
	quick_print("  blocks missing", missing)
	# Every drone fills part of a layer at once. They wait for each other between layers,
	# because sand needs the full layer below it.
	for layer in range(1, levels + 1):
		rad = levels - layer
		todo = []
		for dy in range(-rad, rad + 1):
			for dx in range(-rad, rad + 1):
				t = ((cy + dy) % n) * n + (cx + dx) % n
				have = zf
				if t in height:
					have = height[t]
				if have < zf + layer:
					todo.append(t)
		place_batch(todo)

	goto(cx, cy)
	power = num_items(Items.Power)
	for i in range(100):
		if can_harvest():
			harvest()
			quick_print("  harvested, power gained", num_items(Items.Power) - power)
			return side
		do_a_flip()
	quick_print("  no sunflower to harvest, ground", get_ground_type(), "entity", get_entity_type())
	# Only checked when the restore failed: a restored pyramid disappears, so every tile would look wrong.
	wrong = run_all(verify, [cx, cy, levels, zf])
	if len(wrong) > 0:
		quick_print("  tiles that don't match a full pyramid:", len(wrong) // 3)
		k = 0
		while k < len(wrong) and k < 30:
			quick_print("    at", wrong[k] % n, wrong[k] // n, "height", wrong[k + 1] - zf, "should be", wrong[k + 2] - zf)
			k += 3
	return 0

rounds = 0
restored = 0
while True:
	clear()
	rounds += 1
	side = one_pyramid()
	if side > 0:
		restored += 1
	quick_print("round", rounds, "side", side, "restored so far", restored)
