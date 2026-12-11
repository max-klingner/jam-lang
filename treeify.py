from __future__ import annotations
from dataclasses import dataclass
from errors import CompileError
from tokenizer import Token, TK


@dataclass
class BinOp:
	op: str			 # "+", "-", "<", ">", ":"
	left: Expression
	right: Expression

Atom = str | int # ident or number
Expression = BinOp | Atom

@dataclass
class Assign:
	target: str # ident
	source: Expression

@dataclass
class If:
	condition: Expression # so "if (abc)" is ok, something is truthy if it evaluates to not 0
	body: list[Statement]

@dataclass
class While:
	condition: Expression
	body: list[Statement]

Statement = Assign | If | While

def treeify(tokens: list[Token]) -> list[Statement]:
	pos = 0
	def peek() -> Token:
		if pos >= len(tokens):
			raise CompileError("Unexpected end of input")
		return tokens[pos]
	def consume(expected: TK | list[TK] | None = None) -> Token:
		nonlocal pos
		allowed = [expected] if isinstance(expected, TK) else expected
		tok = peek()
		names = " or ".join(k.name for k in allowed) if allowed else "a token"
		if allowed is not None and tok.kind not in allowed:
			raise CompileError(f"Expected {names} but got '{tok.value}'")
		pos += 1
		return tok

	def parse_expression() -> Expression:
		PREC = {
			TK.AND: 1, TK.XOR: 1, TK.OR: 1,
			TK.LESS: 2, TK.LESSE: 2, TK.MORE: 2, TK.MOREE: 2, TK.SAME: 2, TK.NSAME: 2,
			TK.PLUS: 3, TK.MINUS: 3,
		}
		def parse_atom() -> Expression:
			tok = consume([TK.NUMBER, TK.IDENT, TK.LPAREN])
			if tok.kind == TK.NUMBER:
				return int(tok.value)
			elif tok.kind == TK.IDENT:
				return tok.value
			else: # tok.kind == TK.LPAREN
				inner = parse_binop(0)
				consume(TK.RPAREN)
				return inner

		def parse_binop(min_prec: int) -> Expression:
			left = parse_atom()
			while True:
				tok = peek()
				if tok.kind not in PREC or PREC[tok.kind] < min_prec:
					break
				op = consume()
				right = parse_binop(PREC[op.kind] + 1)  # +1 keeps it left associative
				left = BinOp(op.value, left, right)
			return left

		return parse_binop(0)

	def parse_block(depth: int) -> list[Statement]:
		def at_blank_line() -> bool:
			# a blank line is zero or more indents followed by a newline.
			i = pos
			while i < len(tokens) and tokens[i].kind == TK.INDEN:
				i += 1
			return tokens[i].kind == TK.NEWLINE

		statements: list[Statement] = []
		while True:
			while at_blank_line():
				while peek().kind == TK.INDEN:
					consume(TK.INDEN)
				consume(TK.NEWLINE)

			for i in range(depth):
				if tokens[pos + i].kind != TK.INDEN:
					return statements
			for _ in range(depth):
				consume(TK.INDEN)

			tok = peek()
			if tok.kind == TK.EOF:
				return statements

			tok = consume([TK.KEYW, TK.IDENT])
			if tok.kind == TK.KEYW:
				condition = parse_expression()
				consume(TK.NEWLINE)
				body = parse_block(depth + 1)
				if tok.value == "if":
					statements.append(If(condition, body))
				elif tok.value == "while":
					statements.append(While(condition, body))
			elif tok.kind == TK.IDENT:
				target = tok
				consume(TK.ASIGN)
				source = parse_expression()
				statements.append(Assign(target.value, source))
				consume(TK.NEWLINE)

	return parse_block(0)
