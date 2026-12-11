from assemble import AInstr, Comment

def jasonify(things: list[AInstr | Comment]) -> str:
	instruction_count = 0
	out = ""
	out += "NOP 0"
	for thing in things:
		if isinstance(thing, AInstr):
			instruction_count += 1
			out += thing.op + " " + str(thing.v) + " "
		else: # isinstance(thing, Comment)
			out += f"\n/* {thing.text} */\n"
	if not out.endswith("\n"):
		out += "\n"
	
	print(f"Compiled to {instruction_count} instructions ({instruction_count * 12 / 8} bytes)")

	return out