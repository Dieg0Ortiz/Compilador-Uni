from parser_ast import *

class CodeGenerator:
    def __init__(self):
        self.code = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def add_instruction(self, op, arg1=None, arg2=None, result=None):
        self.code.append((op, arg1, arg2, result))

    def generate(self, node):
        self.visit(node)
        return self.code

    def visit(self, node):
        if isinstance(node, Program):
            for stmt in node.statements:
                self.visit(stmt)
        elif isinstance(node, Block):
            for stmt in node.statements:
                self.visit(stmt)
        elif isinstance(node, VarDeclaration):
            if node.expr:
                res = self.visit(node.expr)
                self.add_instruction('ASSIGN', res, None, node.id_token.value)
            else:
                if node.var_type == 'flotante':
                    val = "0.0"
                elif node.var_type == 'cadena':
                    val = '""'
                else:
                    val = "0"
                self.add_instruction('ASSIGN', val, None, node.id_token.value)
        elif isinstance(node, Assignment):
            res = self.visit(node.expr)
            self.add_instruction('ASSIGN', res, None, node.id_token.value)
        elif isinstance(node, PrintStmt):
            res = self.visit(node.expr)
            self.add_instruction('PRINT', res, None, None)
        elif isinstance(node, ReadStmt):
            self.add_instruction('READ', None, None, node.id_token.value)
        elif isinstance(node, IfStmt):
            cond_res = self.visit(node.condition)
            label_else = self.new_label()
            label_end = self.new_label()
            self.add_instruction('IF_FALSE_GOTO', cond_res, None, label_else)
            self.visit(node.then_block)
            if node.else_block:
                self.add_instruction('GOTO', None, None, label_end)
            self.add_instruction('LABEL', label_else, None, None)
            if node.else_block:
                self.visit(node.else_block)
                self.add_instruction('LABEL', label_end, None, None)
        elif isinstance(node, WhileStmt):
            label_start = self.new_label()
            label_end = self.new_label()
            self.add_instruction('LABEL', label_start, None, None)
            cond_res = self.visit(node.condition)
            self.add_instruction('IF_FALSE_GOTO', cond_res, None, label_end)
            self.visit(node.body)
            self.add_instruction('GOTO', None, None, label_start)
            self.add_instruction('LABEL', label_end, None, None)
        elif isinstance(node, DoWhileStmt):
            label_start = self.new_label()
            self.add_instruction('LABEL', label_start, None, None)
            self.visit(node.body)
            cond_res = self.visit(node.condition)
            self.add_instruction('IF_GOTO', cond_res, None, label_start)
        elif isinstance(node, ForStmt):
            self.visit(node.init)
            label_start = self.new_label()
            label_end = self.new_label()
            self.add_instruction('LABEL', label_start, None, None)
            cond_res = self.visit(node.condition)
            self.add_instruction('IF_FALSE_GOTO', cond_res, None, label_end)
            self.visit(node.body)
            self.visit(node.increment)
            self.add_instruction('GOTO', None, None, label_start)
            self.add_instruction('LABEL', label_end, None, None)
        elif isinstance(node, SwitchStmt):
            cond_res = self.visit(node.condition)
            label_end = self.new_label()
            
            # Pass end label down so breaks can work
            self.current_loop_end = label_end 
            
            # Cases logic
            case_labels = [self.new_label() for _ in node.cases]
            default_label = self.new_label() if node.default_case else label_end
            
            for i, (case_expr, _) in enumerate(node.cases):
                case_res = self.visit(case_expr)
                t = self.new_temp()
                self.add_instruction('EQ', cond_res, case_res, t)
                self.add_instruction('IF_GOTO', t, None, case_labels[i])
            self.add_instruction('GOTO', None, None, default_label)
            
            for i, (_, block) in enumerate(node.cases):
                self.add_instruction('LABEL', case_labels[i], None, None)
                self.visit(block)
                self.add_instruction('GOTO', None, None, label_end)
            
            if node.default_case:
                self.add_instruction('LABEL', default_label, None, None)
                self.visit(node.default_case)
                
            self.add_instruction('LABEL', label_end, None, None)

        elif isinstance(node, BinOp):
            left_res = self.visit(node.left)
            right_res = self.visit(node.right)
            t = self.new_temp()
            # Mapeamos operaciones
            op_map = {
                'T_PLUS': 'ADD', 'T_MINUS': 'SUB', 'T_MUL': 'MUL', 'T_DIV': 'DIV',
                'T_EQ': 'EQ', 'T_NEQ': 'NEQ', 'T_LT': 'LT', 'T_GT': 'GT', 'T_LTE': 'LTE', 'T_GTE': 'GTE',
                'T_AND': 'AND', 'T_OR': 'OR'
            }
            op_code = op_map[node.op.type]
            self.add_instruction(op_code, left_res, right_res, t)
            return t
        elif isinstance(node, UnaryOp):
            res = self.visit(node.expr)
            t = self.new_temp()
            op = 'NEG' if node.op.type == 'T_MINUS' else 'NOT'
            self.add_instruction(op, res, None, t)
            return t
        elif isinstance(node, Literal):
            return node.token.value
        elif isinstance(node, Identifier):
            return node.token.value


class TACInterpreter:
    def __init__(self, tac):
        self.tac = tac
        self.memory = {}
        self.labels = {}
        for index, instr in enumerate(self.tac):
            if instr[0] == 'LABEL':
                self.labels[instr[1]] = index

    def resolve_val(self, operand):
        if str(operand).startswith('"') and str(operand).endswith('"'):
            return str(operand)[1:-1]
        if str(operand) in self.memory:
            return self.memory[operand]
        # Es numero o booleano (lit)
        try:
            if '.' in str(operand):
                return float(operand)
            return int(operand)
        except ValueError:
            return operand

    def run(self):
        print("\n--- Ejecución del Código Objeto (Intérprete TAC) ---")
        pc = 0
        while pc < len(self.tac):
            instr = self.tac[pc]
            op, arg1, arg2, result = instr
            
            if op == 'ASSIGN':
                self.memory[result] = self.resolve_val(arg1)
            elif op == 'PRINT':
                print(self.resolve_val(arg1))
            elif op == 'READ':
                val = input(f"Ingresa valor para {result}: ")
                # Try inferring type
                try:
                    if '.' in val:
                        self.memory[result] = float(val)
                    else:
                        self.memory[result] = int(val)
                except ValueError:
                    self.memory[result] = val
            elif op == 'ADD':
                self.memory[result] = self.resolve_val(arg1) + self.resolve_val(arg2)
            elif op == 'SUB':
                self.memory[result] = self.resolve_val(arg1) - self.resolve_val(arg2)
            elif op == 'MUL':
                self.memory[result] = self.resolve_val(arg1) * self.resolve_val(arg2)
            elif op == 'DIV':
                # División float si ambos son numericos
                self.memory[result] = self.resolve_val(arg1) / self.resolve_val(arg2)
            elif op == 'EQ':
                self.memory[result] = self.resolve_val(arg1) == self.resolve_val(arg2)
            elif op == 'NEQ':
                self.memory[result] = self.resolve_val(arg1) != self.resolve_val(arg2)
            elif op == 'LT':
                self.memory[result] = self.resolve_val(arg1) < self.resolve_val(arg2)
            elif op == 'GT':
                self.memory[result] = self.resolve_val(arg1) > self.resolve_val(arg2)
            elif op == 'LTE':
                self.memory[result] = self.resolve_val(arg1) <= self.resolve_val(arg2)
            elif op == 'GTE':
                self.memory[result] = self.resolve_val(arg1) >= self.resolve_val(arg2)
            elif op == 'AND':
                self.memory[result] = self.resolve_val(arg1) and self.resolve_val(arg2)
            elif op == 'OR':
                self.memory[result] = self.resolve_val(arg1) or self.resolve_val(arg2)
            elif op == 'NOT':
                self.memory[result] = not self.resolve_val(arg1)
            elif op == 'NEG':
                self.memory[result] = -self.resolve_val(arg1)
            elif op == 'GOTO':
                pc = self.labels[result]
                continue
            elif op == 'IF_FALSE_GOTO':
                if not self.resolve_val(arg1):
                    pc = self.labels[result]
                    continue
            elif op == 'IF_GOTO':
                if self.resolve_val(arg1):
                    pc = self.labels[result]
                    continue
            elif op == 'LABEL':
                pass # Nada que hacer, ya se resolvió

            pc += 1
        print("--- Fin de Ejecución ---")
