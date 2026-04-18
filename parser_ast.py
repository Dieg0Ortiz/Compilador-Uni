class ASTNode:
    pass

class Program(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements

class VarDeclaration(ASTNode):
    def __init__(self, var_type, id_token, expr=None):
        self.var_type = var_type
        self.id_token = id_token
        self.expr = expr

class Assignment(ASTNode):
    def __init__(self, id_token, expr):
        self.id_token = id_token
        self.expr = expr

class PrintStmt(ASTNode):
    def __init__(self, expr):
        self.expr = expr

class ReadStmt(ASTNode):
    def __init__(self, id_token):
        self.id_token = id_token

class IfStmt(ASTNode):
    def __init__(self, condition, then_block, else_block=None):
        self.condition = condition
        self.then_block = then_block
        self.else_block = else_block

class WhileStmt(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body

class DoWhileStmt(ASTNode):
    def __init__(self, body, condition):
        self.body = body
        self.condition = condition

class ForStmt(ASTNode):
    def __init__(self, init, condition, increment, body):
        self.init = init
        self.condition = condition
        self.increment = increment
        self.body = body

class SwitchStmt(ASTNode):
    def __init__(self, condition, cases, default_case=None):
        self.condition = condition
        self.cases = cases  # list of (expr, list of statements)
        self.default_case = default_case

class BinOp(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right

class UnaryOp(ASTNode):
    def __init__(self, op, expr):
        self.op = op
        self.expr = expr

class Literal(ASTNode):
    def __init__(self, token, value_type):
        self.token = token
        self.value_type = value_type

class Identifier(ASTNode):
    def __init__(self, token):
        self.token = token

class ParserError(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current_token(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def match(self, token_type):
        curr = self.current_token()
        if curr and curr.type == token_type:
            self.pos += 1
            return curr
        return None

    def expect(self, token_type):
        curr = self.current_token()
        if curr and curr.type == token_type:
            self.pos += 1
            return curr
        raise ParserError(f"Se esperaba '{token_type}', pero se encontró '{curr.type if curr else 'EOF'}' ('{curr.value if curr else ''}') en la línea {curr.line if curr else 'desconocida'}, columna {curr.column if curr else 'desconocida'}")

    def parse(self):
        statements = []
        while self.current_token() and self.current_token().type != 'T_EOF':
            statements.append(self.parse_statement())
        return Program(statements)

    def parse_statement(self):
        curr = self.current_token()
        if curr.type in ('T_ENTERO', 'T_FLOTANTE', 'T_CADENA'):
            return self.parse_declaration()
        elif curr.type == 'T_ID':
            return self.parse_assignment()
        elif curr.type == 'T_IMPRIMIR':
            return self.parse_print()
        elif curr.type == 'T_LEER':
            return self.parse_read()
        elif curr.type == 'T_SI':
            return self.parse_if()
        elif curr.type == 'T_MIENTRAS':
            return self.parse_while()
        elif curr.type == 'T_HACER':
            return self.parse_do_while()
        elif curr.type == 'T_PARA':
            return self.parse_for()
        elif curr.type == 'T_SEGUN':
            return self.parse_switch()
        elif curr.type == 'T_LBRACE':
            return self.parse_block()
        else:
            raise ParserError(f"Sentencia inválida comenzando con '{curr.value}' en la línea {curr.line}")

    def parse_block(self):
        self.expect('T_LBRACE')
        statements = []
        while self.current_token() and self.current_token().type != 'T_RBRACE':
            statements.append(self.parse_statement())
        self.expect('T_RBRACE')
        return Block(statements)

    def parse_declaration(self):
        var_type = self.current_token().value
        self.pos += 1  # Consume type
        id_token = self.expect('T_ID')
        expr = None
        if self.match('T_ASSIGN'):
            expr = self.parse_expr()
        self.expect('T_SEMICOLON')
        return VarDeclaration(var_type, id_token, expr)

    def parse_assignment(self):
        id_token = self.expect('T_ID')
        self.expect('T_ASSIGN')
        expr = self.parse_expr()
        self.expect('T_SEMICOLON')
        return Assignment(id_token, expr)

    def parse_assignment_no_semi(self):
        id_token = self.expect('T_ID')
        self.expect('T_ASSIGN')
        expr = self.parse_expr()
        return Assignment(id_token, expr)

    def parse_print(self):
        self.expect('T_IMPRIMIR')
        self.expect('T_LPAREN')
        expr = self.parse_expr()
        self.expect('T_RPAREN')
        self.expect('T_SEMICOLON')
        return PrintStmt(expr)

    def parse_read(self):
        self.expect('T_LEER')
        self.expect('T_LPAREN')
        id_token = self.expect('T_ID')
        self.expect('T_RPAREN')
        self.expect('T_SEMICOLON')
        return ReadStmt(id_token)

    def parse_if(self):
        self.expect('T_SI')
        self.expect('T_LPAREN')
        condition = self.parse_expr()
        self.expect('T_RPAREN')
        then_block = self.parse_block()
        else_block = None
        if self.match('T_SINO'):
            if self.current_token().type == 'T_SI':
                else_block = self.parse_if()
            else:
                else_block = self.parse_block()
        return IfStmt(condition, then_block, else_block)

    def parse_while(self):
        self.expect('T_MIENTRAS')
        self.expect('T_LPAREN')
        condition = self.parse_expr()
        self.expect('T_RPAREN')
        body = self.parse_block()
        return WhileStmt(condition, body)

    def parse_do_while(self):
        self.expect('T_HACER')
        body = self.parse_block()
        self.expect('T_MIENTRAS')
        self.expect('T_LPAREN')
        condition = self.parse_expr()
        self.expect('T_RPAREN')
        self.expect('T_SEMICOLON')
        return DoWhileStmt(body, condition)

    def parse_for(self):
        self.expect('T_PARA')
        self.expect('T_LPAREN')
        curr = self.current_token()
        if curr.type in ('T_ENTERO', 'T_FLOTANTE', 'T_CADENA'):
            init = self.parse_declaration() # Consumes semicolon
        else:
            init = self.parse_assignment() # Consumes semicolon
            
        condition = self.parse_expr()
        self.expect('T_SEMICOLON')
        increment = self.parse_assignment_no_semi()
        self.expect('T_RPAREN')
        body = self.parse_block()
        return ForStmt(init, condition, increment, body)

    def parse_switch(self):
        self.expect('T_SEGUN')
        self.expect('T_LPAREN')
        condition = self.parse_expr()
        self.expect('T_RPAREN')
        self.expect('T_LBRACE')
        cases = []
        default_case = None
        
        while self.current_token() and self.current_token().type in ('T_CASO', 'T_DEFECTO'):
            if self.match('T_CASO'):
                case_expr = self.parse_expr()
                self.expect('T_COLON')
                stmts = []
                while self.current_token() and self.current_token().type not in ('T_CASO', 'T_DEFECTO', 'T_RBRACE'):
                    if self.match('T_ROMPER'):
                        self.expect('T_SEMICOLON')
                        break
                    stmts.append(self.parse_statement())
                cases.append((case_expr, Block(stmts)))
            elif self.match('T_DEFECTO'):
                self.expect('T_COLON')
                stmts = []
                while self.current_token() and self.current_token().type != 'T_RBRACE':
                    if self.match('T_ROMPER'):
                        self.expect('T_SEMICOLON')
                        break
                    stmts.append(self.parse_statement())
                default_case = Block(stmts)
                break
                
        self.expect('T_RBRACE')
        return SwitchStmt(condition, cases, default_case)

    # Expresiones
    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        node = self.parse_and()
        while self.current_token() and self.current_token().type == 'T_OR':
            op = self.expect('T_OR')
            right = self.parse_and()
            node = BinOp(node, op, right)
        return node

    def parse_and(self):
        node = self.parse_equality()
        while self.current_token() and self.current_token().type == 'T_AND':
            op = self.expect('T_AND')
            right = self.parse_equality()
            node = BinOp(node, op, right)
        return node

    def parse_equality(self):
        node = self.parse_relational()
        while self.current_token() and self.current_token().type in ('T_EQ', 'T_NEQ'):
            op = self.current_token()
            self.pos += 1
            right = self.parse_relational()
            node = BinOp(node, op, right)
        return node

    def parse_relational(self):
        node = self.parse_additive()
        while self.current_token() and self.current_token().type in ('T_LT', 'T_GT', 'T_LTE', 'T_GTE'):
            op = self.current_token()
            self.pos += 1
            right = self.parse_additive()
            node = BinOp(node, op, right)
        return node

    def parse_additive(self):
        node = self.parse_multiplicative()
        while self.current_token() and self.current_token().type in ('T_PLUS', 'T_MINUS'):
            op = self.current_token()
            self.pos += 1
            right = self.parse_multiplicative()
            node = BinOp(node, op, right)
        return node

    def parse_multiplicative(self):
        node = self.parse_unary()
        while self.current_token() and self.current_token().type in ('T_MUL', 'T_DIV'):
            op = self.current_token()
            self.pos += 1
            right = self.parse_unary()
            node = BinOp(node, op, right)
        return node

    def parse_unary(self):
        curr = self.current_token()
        if curr and curr.type in ('T_MINUS', 'T_NOT'):
            op = self.current_token()
            self.pos += 1
            expr = self.parse_unary()
            return UnaryOp(op, expr)
        return self.parse_primary()

    def parse_primary(self):
        curr = self.current_token()
        if curr.type == 'T_INT_LIT':
            self.pos += 1
            return Literal(curr, 'entero')
        elif curr.type == 'T_FLOAT_LIT':
            self.pos += 1
            return Literal(curr, 'flotante')
        elif curr.type == 'T_STR_LIT':
            self.pos += 1
            return Literal(curr, 'cadena')
        elif curr.type == 'T_ID':
            self.pos += 1
            return Identifier(curr)
        elif curr.type == 'T_LPAREN':
            self.pos += 1
            expr = self.parse_expr()
            self.expect('T_RPAREN')
            return expr
        else:
            raise ParserError(f"Se esperaba una expresión (número, variable, etc.), pero se encontró '{curr.value}' en la línea {curr.line}")
