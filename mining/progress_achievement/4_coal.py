# Achievement: Coal (find a coal block).
# Digs straight down with the mining helmet on, until you stop it. Coal sits in thin sheets in the dirt
# just below the surface, so the column runs into one quickly. Coal only counts when the drone digs it
# directly, and every coal block mined this way is logged to output.txt.
clear()
change_hat(Hats.Mining_Hat)
coal = num_items(Items.Coal)
while True:
	dig()
	if num_items(Items.Coal) > coal:
		coal = num_items(Items.Coal)
		quick_print("coal mined at z", get_pos_z(), "total", coal)
