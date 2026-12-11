from tokenizer import tokenize
from treeify import treeify
from flatten import flatten
from assemble import assemble
from jasonify import jasonify

def compile_file(filename: str) -> str:
	with open(filename) as f:
		raw = f.read()
	tokens = tokenize(raw)
	statements = treeify(tokens)
	instructions = flatten(statements)
	assembled = assemble(instructions)
	return jasonify(assembled)

if __name__ == "__main__":
	assembled = compile_file("program.jam")
	with open("program.jams", "w") as f:
		f.write(assembled)