import re
import typing

with open("program.jams") as f:
	program = f.read()
program = re.sub(r"/\*.*?\*/", " ", program, flags=re.DOTALL).split()

r1 = 0
r2 = 0
memory: list[int] = [0 for _ in range(256)]
program_i = 0

alu_operations: list[typing.Callable[[ int, int ], int]] = [
	lambda a, b: a + b,
	lambda a, b: a - b,
	lambda a, b: a * b,
	lambda a, b: a // b,
	lambda a, b: 255 if a == b else 0,
	lambda a, b: 255 if a != b else 0,
	lambda a, b: 255 if a >= b else 0,
	lambda a, b: 255 if a <= b else 0,
	lambda a, b: 255 if a > b else 0,
	lambda a, b: 255 if a < b else 0,
	lambda a, b: a & b,
	lambda a, b: a | b,
	lambda a, b: (a | b) & (255 - (a & b))
]

def print_state():
	idx = next((i+1 for i in range(len(memory) - 1, -1, -1) if memory[i] != 0), 1)
	cropped_mem = memory[:idx]
	print(f"\t=>\tR1={r1}, R2={r2}, M={",".join([str(x) for x in cropped_mem])}")

while program_i * 2 < len(program):
	# unpack instruction
	instr = program[program_i*2]
	value = int(program[(program_i*2)+1])
	program_i += 1
	# exec
	if instr == "NOP": pass
	elif instr == "SET": r1 = value
	elif instr == "R2": r2 = r1
	elif instr == "ALU": r1 = alu_operations[value](r2, r1)
	elif instr == "XOR": r1 = (value | r1) & (255 - (value & r1))
	elif instr == "GET": r1 = memory[r1]
	elif instr == "WRT": memory[r1] = r2
	elif instr == "JMP": program_i += ((value if value < 128 else -(value-128)) - 1) if r1 != 0 else 0
	else: raise ValueError(instr)
	# detect infinite loops
	if instr == "JMP" and (value == 0 or value == 128):
		raise RecursionError

print(memory)
