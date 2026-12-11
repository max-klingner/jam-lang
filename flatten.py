from __future__ import annotations

from dataclasses import dataclass

from errors import CompileError
from treeify import Statement, BinOp, Expression, Atom, Assign, If, While

@dataclass
class Chain:
	target: str
	first: Atom
	steps: list[tuple[str, Atom]] # (op, right operand)

@dataclass
class Flag:
	name: str

@dataclass
class GotoUnless: # go to to Flag with corresponding name
	condition: Atom
	flag: str

Instruction = Chain | Flag | GotoUnless

# if <condition>

# gotounless <condition> end
# <body>
# flag end


# while <condition>

# flag start
# gotounless <condition> end
# <body>
# goto start
# flag end


def flatten(statements: list[Statement]) -> list[Instruction]:
	instructions: list[Instruction] = []

	new_ident_i = 0
	def new_ident():
		nonlocal new_ident_i
		new_ident_i += 1
		return f"%{new_ident_i}"

	new_flag_name_i = 0
	def new_flag_name():
		nonlocal new_flag_name_i
		new_flag_name_i += 1
		return f"@{new_flag_name_i}"

	def chain_for(expression: Expression) -> tuple[Atom, list[tuple[str, Atom]]]:
		if isinstance(expression, Atom):
			return (expression, [])
		else: # BinOp
			commutative = {"+", "*", "&", "|", "^", "=", "!="}
			flips = {">": "<", "<": ">", ">=": "<=", "<=": ">="}

			first: Atom | None = None
			steps: list[tuple[str, Atom]] = []

			def add_to_steps(bin_op: BinOp):
				nonlocal first
				left, right = bin_op.left, bin_op.right
				if isinstance(right, Atom):
					if isinstance(left, Atom):
						first = left
						steps.append((bin_op.op, right))
					else: # left is a BinOp
						add_to_steps(left)
						steps.append((bin_op.op, right))
				else: # right is a BinOp
					if isinstance(left, Atom):
						if bin_op.op in commutative:
							add_to_steps(right)
							steps.append((bin_op.op, left))
						elif bin_op.op in flips:
							add_to_steps(right)
							steps.append((flips[bin_op.op], left))
						else: # order matters
							add_to_steps(BinOp(bin_op.op, left, get_ident_for(right)))
					else: # both sides compound
						right_ident: str = get_ident_for(right)
						add_to_steps(left)
						steps.append((bin_op.op, right_ident))

			add_to_steps(expression)

			if first is not None:
				return (first, steps)
			else:
				raise CompileError("Super spooky wierd bug alert")

	def get_ident_for(expression) -> str:
		ident = new_ident()
		instructions.append(Chain(ident, *chain_for(expression)))
		return ident

	def flatten_statement(statement: Statement):
		if isinstance(statement, Assign):
			instructions.append(Chain(statement.target, *chain_for(statement.source)))
		elif isinstance(statement, If):
			end_flag_name = new_flag_name()
			instructions.append(GotoUnless(get_ident_for(statement.condition), end_flag_name))
			for sub_statement in statement.body:
				flatten_statement(sub_statement)
			instructions.append(Flag(end_flag_name))
		elif isinstance(statement, While):
			start_flag_name = new_flag_name()
			end_flag_name = new_flag_name()
			instructions.append(Flag(start_flag_name))
			instructions.append(GotoUnless(get_ident_for(statement.condition), end_flag_name))
			for sub_statement in statement.body:
				flatten_statement(sub_statement)
			instructions.append(GotoUnless(0, start_flag_name))
			instructions.append(Flag(end_flag_name))

	for statement in statements:
		flatten_statement(statement)
	return instructions
