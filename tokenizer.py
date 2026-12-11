from __future__ import annotations

from enum import Enum, auto
from dataclasses import dataclass

from errors import CompileError


class TK(Enum):
	NEWLINE = auto() # newline			"\n"
	INDEN = auto()	 # indent			"\t"
	NUMBER = auto()	 # number
	IDENT = auto()	 # identifier
	LPAREN = auto()	 # left parenthesis	 "("
	RPAREN = auto()	 # right parenthesis ")"
	PLUS = auto()	 # plus				 "+"
	MINUS = auto()	 # minus			 "-"
	AND = auto()	 # and				 "&"
	OR = auto()		 # or				 "|"
	XOR = auto()	 # xor				 "^"
	ASIGN = auto()	 # asign			 ":"
	LESS = auto()	 # less than		 "<"
	MORE = auto()	 # more than		 ">"
	LESSE = auto()	 # less or equal	 "<="
	MOREE = auto()	 # more or equal	 ">="
	SAME = auto()	 # same as			 "="
	NSAME = auto()	 # not same as		 "!="
	KEYW = auto()	 # keyword
	EOF = auto()	 # end of file

keywords = ["if", "while"]

@dataclass
class Token:
	kind: TK
	value: str


class UnexpectedTokenStartError(CompileError): pass

def tokenize(raw) -> list[Token]:
	tokens = []
	i = 0
	while i < len(raw):
		c = raw[i]
		if c == "\n":
			tokens.append(Token(TK.NEWLINE, c)); i += 1
		elif c == "\t":
			tokens.append(Token(TK.INDEN, c)); i += 1
		elif c.isspace():
			i += 1
		elif c.isdigit():
			start = i
			while i < len(raw) and raw[i].isdigit():
				i += 1
			tokens.append(Token(TK.NUMBER, raw[start:i]))
		elif c.isalpha():
			start = i
			while i < len(raw) and raw[i].isalnum():
				i += 1
			word: str = raw[start:i]
			if word in keywords:
				tokens.append(Token(TK.KEYW, word))
			else:
				tokens.append(Token(TK.IDENT, word))
		elif c == "(":
			tokens.append(Token(TK.LPAREN, c)); i += 1
		elif c == ")":
			tokens.append(Token(TK.RPAREN, c)); i += 1
		elif c == "+":
			tokens.append(Token(TK.PLUS, c)); i += 1
		elif c == "-":
			tokens.append(Token(TK.MINUS, c)); i += 1
		elif c == "&":
			tokens.append(Token(TK.AND, c)); i += 1
		elif c == "|":
			tokens.append(Token(TK.OR, c)); i += 1
		elif c == "^":
			tokens.append(Token(TK.XOR, c)); i += 1
		elif c == ":":
			tokens.append(Token(TK.ASIGN, c)); i += 1
		elif c == "=":
			tokens.append(Token(TK.SAME, c)); i += 1
		elif c == "!":
			if i + 1 < len(raw) and raw[i + 1] == "=":
				tokens.append(Token(TK.NSAME, "!=")); i += 2
			else:
				raise UnexpectedTokenStartError(f"Expected '='after '!', got '{c}'")
		elif c == "<":
			if i + 1 < len(raw) and raw[i + 1] == "=":
				tokens.append(Token(TK.LESSE, "<=")); i += 2
			else:
				tokens.append(Token(TK.LESS, c)); i += 1
		elif c == ">":
			if i + 1 < len(raw) and raw[i + 1] == "=":
				tokens.append(Token(TK.MOREE, ">=")); i += 2
			else:
				tokens.append(Token(TK.MORE, c)); i += 1
		else:
			raise UnexpectedTokenStartError(f"Got an unexpected '{c}'")
	if tokens and tokens[-1].kind != TK.NEWLINE: # add on final newline if not already there
		tokens.append(Token(TK.NEWLINE, "\n"))
	tokens.append(Token(TK.EOF, ""))
	return tokens

if __name__ == "__main__":
	tests = [
"""i : 3
""",
"""abc : 2
abc : abc + 4
""",
"""def : 3 + (5 - 2)
""",
"""hij : 3 - 2 + 4 - 1
""",
"""if (klm = 3)
	klm : klm + 1
"""
"""while (nop > 4)
	i : 2
	i : i - (4 - 3)
""",
"""abc : 4 - (1 + 3)

i : 0
while (i < 10)
	abc : abc + i
	i : i + 1
abc : abc - 1
""",
"""if (i >= 4)
""",
"""while (i <= 10)
	i : i + 1
""",
"""if (i != 5)
"""]
	correct_results = [[TK.IDENT, TK.ASIGN, TK.NUMBER, TK.NEWLINE, TK.EOF],
					   [TK.IDENT, TK.ASIGN, TK.NUMBER, TK.NEWLINE,
						TK.IDENT, TK.ASIGN, TK.IDENT, TK.PLUS, TK.NUMBER, TK.NEWLINE,
						TK.EOF],
					   [TK.IDENT, TK.ASIGN, TK.NUMBER, TK.PLUS,
						TK.LPAREN, TK.NUMBER, TK.MINUS, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.EOF],
					   [TK.IDENT, TK.ASIGN, TK.NUMBER, TK.MINUS, TK.NUMBER,
						TK.PLUS, TK.NUMBER, TK.MINUS, TK.NUMBER, TK.NEWLINE,
						TK.EOF],
					   [TK.KEYW, TK.LPAREN, TK.IDENT, TK.SAME, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.INDEN, TK.IDENT, TK.ASIGN, TK.IDENT, TK.PLUS, TK.NUMBER, TK.NEWLINE,
						TK.KEYW, TK.LPAREN, TK.IDENT, TK.MORE, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.INDEN, TK.IDENT, TK.ASIGN, TK.NUMBER, TK.NEWLINE,
						TK.INDEN, TK.IDENT, TK.ASIGN, TK.IDENT, TK.MINUS,
						TK.LPAREN, TK.NUMBER, TK.MINUS, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.EOF],
					   [TK.IDENT, TK.ASIGN, TK.NUMBER, TK.MINUS,
						TK.LPAREN, TK.NUMBER, TK.PLUS, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.NEWLINE,
						TK.IDENT, TK.ASIGN, TK.NUMBER, TK.NEWLINE,
						TK.KEYW, TK.LPAREN, TK.IDENT, TK.LESS, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.INDEN, TK.IDENT, TK.ASIGN, TK.IDENT, TK.PLUS, TK.IDENT, TK.NEWLINE,
						TK.INDEN, TK.IDENT, TK.ASIGN, TK.IDENT, TK.PLUS, TK.NUMBER, TK.NEWLINE,
						TK.IDENT, TK.ASIGN, TK.IDENT, TK.MINUS, TK.NUMBER, TK.NEWLINE,
						TK.EOF],
					   [TK.KEYW, TK.LPAREN, TK.IDENT, TK.MOREE, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.EOF],
					   [TK.KEYW, TK.LPAREN, TK.IDENT, TK.LESSE, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.INDEN, TK.IDENT, TK.ASIGN, TK.IDENT, TK.PLUS, TK.NUMBER, TK.NEWLINE,
						TK.EOF],
					   [TK.KEYW, TK.LPAREN, TK.IDENT, TK.NSAME, TK.NUMBER, TK.RPAREN, TK.NEWLINE,
						TK.EOF],
					   ]

	for i, (raw, correct) in enumerate(zip(tests, correct_results)):
		if all(token.kind == k for token, k in zip(tokenize(raw), correct, strict=True)):
			print(f"\033[92mTest {i} succeeded.\033[0m")
		else:
			print(f"\033[91mTest {i} failed.\033[0m")
