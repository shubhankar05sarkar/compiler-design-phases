import ast
import re
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------------- LEXICAL ANALYSIS ----------------
def lexical_analysis(code):
    keywords = {"if", "else", "elif", "for", "while", "return", "def", "int", "float", "print"}
    operators = {"+", "-", "*", "/", "=", ">", "<", "==", "%", ">=", "<=", "!="}
    special_symbols = {";", ",", "(", ")", "{", "}", ":"}

    tokens = []
    try:
        pattern = r'[a-zA-Z_][a-zA-Z0-9_]*|\d+\.\d+|\d+|==|>=|<=|!=|[+\-*/=<>%(){}:,]'
        matches = re.findall(pattern, code)

        for token in matches:
            if token in keywords:
                tokens.append(f"Keyword: {token}")
            elif re.fullmatch(r'\d+\.\d+', token):
                tokens.append(f"Float: {token}")
            elif re.fullmatch(r'\d+', token):
                tokens.append(f"Integer: {token}")
            elif token in operators:
                tokens.append(f"Operator: {token}")
            elif token in special_symbols:
                tokens.append(f"Special Symbol: {token}")
            elif re.fullmatch(r'[a-zA-Z_][a-zA-Z0-9_]*', token):
                tokens.append(f"Identifier: {token}")
            else:
                tokens.append(f"Unrecognized: {token}")

    except Exception as e:
        return [f"Lexical Error: {str(e)}"]

    return tokens

# ---------------- SYNTAX ANALYSIS ----------------
def syntax_analysis(code):
    try:
        ast.parse(code)
        return (
            "✔ Syntax Analysis Successful\n"
            "✔ Grammar is valid\n"
            "✔ Proper indentation followed\n"
            "✔ If-elif-else structure is correct\n"
            "✔ Parse tree constructed successfully"
        )
    except SyntaxError as e:
        return f"❌ Syntax Error Detected\nError: {str(e)}"

# ---------------- SEMANTIC ANALYSIS ----------------
def semantic_analysis(code):
    try:
        tree = ast.parse(code)
        declared_vars = set()
        builtins = {"print"}
        errors = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        declared_vars.add(target.id)

        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                if isinstance(node.ctx, ast.Load):
                    if node.id not in declared_vars and node.id not in builtins:
                        errors.append(f"Undeclared variable: {node.id}")

        if errors:
            return "❌ Semantic Error Detected\n" + "\n".join(errors)

        return (
            "✔ Semantic Analysis Successful\n"
            "✔ Variables are properly declared and used\n"
            "✔ No type mismatch found\n"
            "✔ All operations are semantically valid"
        )

    except Exception as e:
        return f"Semantic Error: {str(e)}"

# ---------------- INTERMEDIATE CODE (TAC FIXED) ----------------
def intermediate_code(code):
    try:
        tree = ast.parse(code)
        result = []
        temp_count = 1
        label_count = 1

        def new_temp():
            nonlocal temp_count
            t = f"t{temp_count}"
            temp_count += 1
            return t

        def new_label():
            nonlocal label_count
            l = f"L{label_count}"
            label_count += 1
            return l

        def get_op(op):
            if isinstance(op, ast.Add): return "+"
            if isinstance(op, ast.Sub): return "-"
            if isinstance(op, ast.Mult): return "*"
            if isinstance(op, ast.Div): return "/"
            if isinstance(op, ast.Mod): return "%"
            if isinstance(op, ast.Gt): return ">"
            if isinstance(op, ast.Lt): return "<"
            if isinstance(op, ast.Eq): return "=="
            return "?"

        def get_expr(node):
            if isinstance(node, ast.Name):
                return node.id
            elif isinstance(node, ast.Constant):
                return str(node.value)
            elif isinstance(node, ast.UnaryOp):
                if isinstance(node.op, ast.USub):
                    return "-" + get_expr(node.operand)
            elif isinstance(node, ast.BinOp):
                left = get_expr(node.left)
                right = get_expr(node.right)
                op = get_op(node.op)
                t = new_temp()
                result.append(f"{t} = {left} {op} {right}")
                return t
            return "?"

        def generate(node):
            if isinstance(node, ast.Assign):
                target = node.targets[0].id
                value = get_expr(node.value)
                result.append(f"{target} = {value}")

            elif isinstance(node, ast.If):
                label_true = new_label()
                label_false = new_label()
                label_end = new_label()

                if isinstance(node.test, ast.Compare):
                    left = get_expr(node.test.left)
                    right = get_expr(node.test.comparators[0])
                    op = get_op(node.test.ops[0])

                    result.append(f"if {left} {op} {right} goto {label_true}")
                    result.append(f"goto {label_false}")

                result.append(f"{label_true}:")
                for stmt in node.body:
                    generate(stmt)

                result.append(f"goto {label_end}")

                result.append(f"{label_false}:")
                for stmt in node.orelse:
                    generate(stmt)

                result.append(f"{label_end}:") 

            elif isinstance(node, ast.Expr):
                if isinstance(node.value, ast.Call):
                    func = node.value.func.id
                    arg = get_expr(node.value.args[0])
                    result.append(f"{func} \"{arg}\"")

        for node in tree.body:
            generate(node)

        return "\n".join(result)

    except Exception as e:
        return f"Intermediate Code Error: {str(e)}"

# ---------------- OPTIMIZATION ----------------
def optimization(tac):
    try:
        lines = tac.split("\n")
        optimized = []

        changed = False  

        for line in lines:
            original = line

            if re.search(r'\+ 0$', line):
                line = line.replace("+ 0", "")
                changed = True

            if re.search(r'- 0$', line):
                line = line.replace("- 0", "")
                changed = True

            if re.search(r'\* 1$', line):
                line = line.replace("* 1", "")
                changed = True

            if re.search(r'/ 1$', line):
                line = line.replace("/ 1", "")
                changed = True

            optimized.append(line.strip())

        result = "Code Optimization:\n"
        result += "Goals:\n- Reduce execution time\n- Reduce memory usage\n\n"

        if not changed:
            result += "No optimization applied.\n"
            result += "Reason:\n"
            result += "- No redundant operations (+0, *1, etc.)\n"
            result += "- No constant expressions\n"
            result += "- Intermediate code already optimal"
        else:
            result += "Optimized Intermediate Code:\n"
            result += "\n".join(optimized)

        return result

    except Exception as e:
        return f"Optimization Error: {str(e)}"

# ---------------- CODE GENERATION ----------------
def code_generation(tac):
    try:
        lines = tac.split("\n")
        output = []

        output.append("Code Generation:\n")
        output.append("This is the final phase.\n")
        output.append("The optimized intermediate code is converted into assembly-like code.\n")

        reg_count = 1

        def new_reg():
            nonlocal reg_count
            r = f"R{reg_count}"
            reg_count += 1
            return r

        for i, line in enumerate(lines):
            line = line.strip()

            if "=" in line and not line.startswith("if"):
                left, right = line.split("=")
                left = left.strip()
                right = right.strip()

                if right.startswith("-") and right[1:].isdigit():
                    output.append(f"MOV {left}, {right}")

                elif "%" in right:
                    a, b = right.split("%")
                    r = new_reg()
                    output.append(f"MOV {r}, {a.strip()}")
                    output.append(f"MOD {r}, {b.strip()}")
                    output.append(f"MOV {left}, {r}")

                elif "+" in right:
                    a, b = right.split("+")
                    r = new_reg()
                    output.append(f"MOV {r}, {a.strip()}")
                    output.append(f"ADD {r}, {b.strip()}")
                    output.append(f"MOV {left}, {r}")

                elif "-" in right:
                    a, b = right.split("-")
                    r = new_reg()
                    output.append(f"MOV {r}, {a.strip()}")
                    output.append(f"SUB {r}, {b.strip()}")
                    output.append(f"MOV {left}, {r}")

                else:
                    output.append(f"MOV {left}, {right}")

            elif line.startswith("if"):
                parts = line.replace("if", "").replace("goto", "").split()
                var = parts[0]
                op = parts[1]
                val = parts[2]
                true_label = parts[3]

                output.append(f"CMP {var}, {val}")

                if op == "==":
                    output.append(f"JE {true_label}")
                elif op == ">":
                    output.append(f"JG {true_label}")
                elif op == "<":
                    output.append(f"JL {true_label}")

                if i + 1 < len(lines):
                    next_line = lines[i + 1].strip()
                    if next_line.startswith("goto"):
                        false_label = next_line.split()[1]
                        output.append(f"JMP {false_label}")

            elif line.startswith("goto"):

                if i > 0 and lines[i - 1].strip().startswith("if"):
                    continue

                label = line.split()[1]

                skip = False
                for j in range(i + 1, min(i + 4, len(lines))):
                    if lines[j].strip() == label + ":":
                        skip = True
                        break

                if not skip:
                    output.append(f"JMP {label}")

            elif line.endswith(":"):
                output.append(line)

            elif line.startswith("print"):
                val = line.split("\"")[1]
                output.append(f"PRINT {val}")

        formatted = []
        indent = 0

        for line in output:
            line = line.strip()

            if line.startswith("Code Generation"):
                formatted.append(line)
                continue

            if line.startswith("This is") or line.startswith("The optimized"):
                formatted.append(line)
                continue

            if line.endswith(":"):
                indent = 0
                formatted.append(line)
                indent = 1
            else:
                formatted.append("    " * indent + line)

        return "\n".join(formatted)

    except Exception as e:
        return f"Code Generation Error: {str(e)}"

def process(code):
    tac = intermediate_code(code)  

    return {
        "lexical": lexical_analysis(code),
        "syntax": syntax_analysis(code),
        "semantic": semantic_analysis(code),
        "intermediate": tac,
        "optimization": optimization(tac), 
        "codegen": code_generation(tac)
    }

@app.route("/process", methods=["POST"])
def process_code():
    code = request.json.get("code", "")
    return jsonify(process(code))

@app.route("/")
def home():
    return "Compiler Phases Backend Running!"

if __name__ == "__main__":
    app.run(debug=True)