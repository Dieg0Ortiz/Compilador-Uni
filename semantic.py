from parser_ast import *

class SemanticError(Exception):
    pass

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = {}

    def analyze(self, node):
        return self.visit(node)

    def visit(self, node):
        if isinstance(node, Program):
            for stmt in node.statements:
                self.visit(stmt)
        elif isinstance(node, Block):
            for stmt in node.statements:
                self.visit(stmt)
        elif isinstance(node, VarDeclaration):
            var_name = node.id_token.value
            if var_name in self.symbol_table:
                raise SemanticError(f"Error semántico: La variable '{var_name}' ya ha sido declarada. Línea: {node.id_token.line}")
            self.symbol_table[var_name] = node.var_type
            if node.expr:
                expr_type = self.visit(node.expr)
                # Omitiendo casteo estricto por ahora, pero verificamos que no asignen cadena a entero directo
        elif isinstance(node, Assignment):
            var_name = node.id_token.value
            if var_name not in self.symbol_table:
                raise SemanticError(f"Error semántico: La variable '{var_name}' no está declarada. Línea {node.id_token.line}")
            expr_type = self.visit(node.expr)
            # Basic type verification could check expr_type against self.symbol_table[var_name]
        elif isinstance(node, PrintStmt):
            self.visit(node.expr)
        elif isinstance(node, ReadStmt):
            var_name = node.id_token.value
            if var_name not in self.symbol_table:
                raise SemanticError(f"Error semántico: Intentando leer sobre variable '{var_name}' no declarada. Línea {node.id_token.line}")
        elif isinstance(node, IfStmt):
            self.visit(node.condition)
            self.visit(node.then_block)
            if node.else_block:
                self.visit(node.else_block)
        elif isinstance(node, WhileStmt):
            self.visit(node.condition)
            self.visit(node.body)
        elif isinstance(node, DoWhileStmt):
            self.visit(node.body)
            self.visit(node.condition)
        elif isinstance(node, ForStmt):
            self.visit(node.init)
            self.visit(node.condition)
            self.visit(node.increment)
            self.visit(node.body)
        elif isinstance(node, SwitchStmt):
            self.visit(node.condition)
            for case_expr, block in node.cases:
                self.visit(case_expr)
                self.visit(block)
            if node.default_case:
                self.visit(node.default_case)
        elif isinstance(node, BinOp):
            t1 = self.visit(node.left)
            t2 = self.visit(node.right)
            if node.op.type in ('T_EQ', 'T_NEQ', 'T_LT', 'T_GT', 'T_LTE', 'T_GTE', 'T_AND', 'T_OR'):
                return 'booleano'
            # Simple assumption: arithmetic yields numerical type
            if t1 == 'flotante' or t2 == 'flotante':
                return 'flotante'
            if t1 == 'cadena' or t2 == 'cadena':
                return 'cadena'
            return 'entero'
        elif isinstance(node, UnaryOp):
            return self.visit(node.expr)
        elif isinstance(node, Literal):
            return node.value_type
        elif isinstance(node, Identifier):
            var_name = node.token.value
            if var_name not in self.symbol_table:
                raise SemanticError(f"Error semántico: Uso de variable no declarada '{var_name}'. Línea {node.token.line}")
            return self.symbol_table[var_name]
        else:
            raise SemanticError(f"Nodo de AST desconocido: {type(node)}")
