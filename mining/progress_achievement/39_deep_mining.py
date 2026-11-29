# Achievement: Deep Mining (reach a depth of -10,000 z).
# Every drone digs the same column in the middle of the farm, so the column goes down as fast as all
# of them together can dig (the trick from tmosest/TheFarmerWasReplaced). The main drone wears the
# Explosive Drill if it's unlocked, so its digs blast through even faster.
# They keep digging until the column is below z -10,000, or they reach bedrock.
# The depth is written to output.txt every 500 levels.
clear()
n = get_world_size()
GOAL = -10001

def to_middle():
	for i in range(n // 2):
		move(East)
		move(North)

def drill(k):
	change_hat(Hats.Mining_Hat)
	to_middle()
	while get_pos_z() > GOAL and get_ground_type() != Grounds.Bedrock:
		dig()
	return 0

helpers = []
for k in range(1, max_drones()):
	dr = spawn_drone(drill, k)
	if dr != None:
		helpers.append(dr)
to_middle()
if num_unlocked(Unlocks.Explosive_Drill) > 0:
	change_hat(Hats.Explosive_Drill)
else:
	change_hat(Hats.Mining_Hat)
mark = 0
while get_pos_z() > GOAL and get_ground_type() != Grounds.Bedrock:
	dig()
	if get_pos_z() < mark - 500:
		mark = get_pos_z()
		quick_print("z", mark)
quick_print("stopped at z", get_pos_z(), "ground", get_ground_type())
for dr in helpers:
	wait_for(dr)
while True:
	do_a_flip()
