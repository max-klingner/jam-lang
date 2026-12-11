from dataclasses import dataclass

from flatten import Instruction, Chain, Flag, GotoUnless
from treeify import Atom
from errors import CompileError

codes_for_alu = {"+": 0, "-": 1, "*": 2, "/": 3, "=": 4, "!=": 5, ">=": 6, "<=": 7, ">": 8, "<": 9, "&": 10, "|": 11, "^": 12}

@dataclass
class AInstr:
	op: str
	v: int = 0

@dataclass
class Comment:
	text: str

def assemble(instructions: list[Instruction]) -> list[AInstr | Comment]:
	UNLIMITED_MEMORY = True

	memory: list[str] = []

	def get_index(ident: str) -> int:
		if ident not in memory:
			memory.append(ident)
		if not UNLIMITED_MEMORY and len(memory) > 15:
			raise CompileError(f"Ran out of memory when adding {ident}")
		return memory.index(ident)

	def put_in_r1(operand: Atom) -> list[AInstr]:
		if isinstance(operand, int):
			return [AInstr("SET", operand)]
		else: # isinstance(operand, str)
			return [AInstr("SET", get_index(operand)), AInstr("GET")]

	def jump_check(condition: Atom, flag: str) -> list[AInstr | Comment]:
		# leaves R1 nonzero exactly when the jump should be taken
		comment = Comment(f"Jumping to {flag} unless {condition}")
		if isinstance(condition, int):
			return [comment, AInstr("SET", 255 if condition == 0 else 0)]
		return [comment, *put_in_r1(condition), AInstr("R2"), AInstr("SET", 0), AInstr("ALU", codes_for_alu["="])]

	mixed: list[AInstr | Comment | Flag | GotoUnless] = []
	for instruction in instructions:
		if isinstance(instruction, Chain):
			target_index = get_index(instruction.target)
			mixed.append(Comment(f"Putting a chain result into {instruction.target} (@i {target_index})"))
			mixed.extend(put_in_r1(instruction.first))
			for step in instruction.steps:
				mixed.append(AInstr("R2"))
				mixed.extend(put_in_r1(step[1])) # atom part
				mixed.append(AInstr("ALU", codes_for_alu[step[0]])) # operation part
			mixed.append(AInstr("R2"))
			mixed.extend(put_in_r1(target_index))
			mixed.append(AInstr("WRT"))

		else: # Flag or GotoUnless
			mixed.append(instruction)

	flag_indexes: dict[str, int] = {}
	i = 0
	for item in mixed:
		if isinstance(item, AInstr):
			i += 1
		elif isinstance(item, Flag):
			flag_indexes[item.name] = i
		elif isinstance(item, GotoUnless):
			check = jump_check(item.condition, item.flag)
			i += sum(isinstance(c, AInstr) for c in check) + 1 # the check plus the JMP

	resolved: list[AInstr | Comment] = []
	i = 0
	for item in mixed:
		if isinstance(item, AInstr):
			resolved.append(item)
			i += 1
		elif isinstance(item, Comment):
			resolved.append(item)
		elif isinstance(item, GotoUnless):
			check = jump_check(item.condition, item.flag)
			resolved.extend(check)
			i += sum(isinstance(c, AInstr) for c in check)
			offset = flag_indexes[item.flag] - i # i is now the JMP's own index so the next tick advances by V instead of 1
			if not -127 <= offset <= 127:
				raise CompileError(f"Jump to {item.flag} is too far ({offset})")
			resolved.append(AInstr("JMP", offset if offset >= 0 else 128 - offset))
			i += 1
		# flags emit no instructions

	return resolved
