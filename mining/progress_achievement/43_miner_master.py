# Achievement: Miner Master (mine 1,000,000 blocks in 1 minute).
# Same method as tmosest/TheFarmerWasReplaced (miner_master.py): one drone in the middle of the farm
# wears the Explosive Drill and digs nonstop. Every dig uses one dynamite and collects every block caught
# in the blast. The other drones don't dig, because the drill is the only thing fast enough here.
# The blocks mined in each minute are written to output.txt, until you stop it.
# Needs the Explosive Drill unlock and a large stock of dynamite (mine_dynamite makes plenty).
clear()
n = get_world_size()
for i in range(n // 2):
	move(East)
	move(North)
change_hat(Hats.Explosive_Drill)
start = get_time()
blocks = num_items(Items.Block)
while num_items(Items.Dynamite) > 0:
	dig()
	if get_time() - start >= 60:
		quick_print("blocks in the last minute", num_items(Items.Block) - blocks, "z", get_pos_z())
		start = get_time()
		blocks = num_items(Items.Block)
	if get_ground_type() == Grounds.Bedrock:
		clear()
		for i in range(n // 2):
			move(East)
			move(North)
		change_hat(Hats.Explosive_Drill)
quick_print("out of dynamite")
