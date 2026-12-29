"""Parse Boolean expressions and generate truth tables without eval()."""
import argparse
import csv
import itertools
import re
import sys

TOKEN = re.compile(r"\s+|->|[()]|[A-Za-z_][A-Za-z0-9_]*")
PRECEDENCE = {"->": 1, "or": 2, "xor": 3, "and": 4}


def tokenize(text):
    if not text or len(text) > 512:
        raise ValueError("expression length must be 1..512 characters")
    tokens, position = [], 0
    while position < len(text):
        match = TOKEN.match(text, position)
        if not match:
            raise ValueError(f"unexpected character at position {position + 1}")
        token = match.group()
        if not token.isspace():
            tokens.append(token)
        position = match.end()
    if not tokens or len(tokens) > 128:
        raise ValueError("provide 1..128 tokens")
    return tokens


class Parser:
    def __init__(self, text):
        self.tokens = tokenize(text)
        self.position = 0
        self.variables = set()

    def peek(self):
        return self.tokens[self.position] if self.position < len(self.tokens) else None

    def parse(self):
        node = self.expression(1)
        if self.peek() is not None:
            raise ValueError(f"unexpected token {self.peek()!r}")
        if len(self.variables) > 10:
            raise ValueError("at most 10 variables")
        return node, sorted(self.variables)

    def expression(self, minimum):
        token = self.peek()
        if token is None:
            raise ValueError("expected operand")
        self.position += 1
        if token == "not":
            left = ("not", self.expression(5))
        elif token == "(":
            left = self.expression(1)
            if self.peek() != ")":
                raise ValueError("missing closing parenthesis")
            self.position += 1
        elif token in {"true", "false"}:
            left = ("constant", token == "true")
        elif token not in PRECEDENCE and token != ")":
            self.variables.add(token)
            left = ("variable", token)
        else:
            raise ValueError(f"expected operand, got {token!r}")
        while self.peek() in PRECEDENCE and PRECEDENCE[self.peek()] >= minimum:
            operator = self.peek()
            self.position += 1
            # Implication is right-associative; other binary operations are left-associative.
            threshold = PRECEDENCE[operator] + (operator != "->")
            left = (operator, left, self.expression(threshold))
        return left


def evaluate(node, values):
    operation = node[0]
    if operation == "constant":
        return node[1]
    if operation == "variable":
        return values[node[1]]
    if operation == "not":
        return not evaluate(node[1], values)
    left, right = evaluate(node[1], values), evaluate(node[2], values)
    return {"and": left and right, "or": left or right,
            "xor": left != right, "->": (not left) or right}[operation]


def truth_table(expression):
    node, variables = Parser(expression).parse()
    rows = []
    for combination in itertools.product([False, True], repeat=len(variables)):
        values = dict(zip(variables, combination))
        rows.append([*combination, evaluate(node, values)])
    positives = sum(row[-1] for row in rows)
    kind = "tautology" if positives == len(rows) else "contradiction" if positives == 0 else "contingent"
    return variables, rows, kind


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("expression", help="quote the whole expression in your shell")
    args = parser.parse_args()
    try:
        variables, rows, kind = truth_table(args.expression)
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow([*variables, "result"])
        writer.writerows([[int(value) for value in row] for row in rows])
        print(f"Classification: {kind}; rows: {len(rows)}", file=sys.stderr)
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
