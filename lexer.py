import re

class Token:
    def __init__(self, type, value, line, column):
         self.type = type
         self.value = value
         self.line = line
         self.column = column
    
    def __repr__(self):
         return f"Token({self.type}, '{self.value}', Linea: {self.line}, Columna: {self.column})"

class LexerError(Exception):
    def __init__(self, message, line, column):
         self.message = message
         self.line = line
         self.column = column
         super().__init__(f"{message} en la linea {line}, columna {column}")

class Lexer:
    # Definición de tokens y expresiones regulares
    KEYWORDS = {
        'entero': 'T_ENTERO',
        'flotante': 'T_FLOTANTE',
        'cadena': 'T_CADENA',
        'si': 'T_SI',
        'sino': 'T_SINO',
        'mientras': 'T_MIENTRAS',
        'hacer': 'T_HACER',
        'para': 'T_PARA',
        'segun': 'T_SEGUN',
        'caso': 'T_CASO',
        'defecto': 'T_DEFECTO',
        'romper': 'T_ROMPER',
        'leer': 'T_LEER',
        'imprimir': 'T_IMPRIMIR'
    }

    TOKENS_REGEX = [
        # Comentarios omitidos antes
        ('COMMENT_MULTILINE', r'/\*.*?\*/'),
        ('COMMENT_SINGLE', r'//[^\n]*'),
        # Tipos de Datos (Litericos)
        ('T_FLOAT_LIT', r'\d+\.\d+'),
        ('T_INT_LIT', r'\d+'),
        ('T_STR_LIT', r'"[^"]*"'),
        
        # Palabras reservadas e identificadores
        ('T_ID', r'[a-zA-Z_][a-zA-Z0-9_]*'),
        
        # Operadores relacionales y lógicos
        ('T_EQ', r'=='),
        ('T_NEQ', r'!='),
        ('T_LTE', r'<='),
        ('T_GTE', r'>='),
        ('T_LT', r'<'),
        ('T_GT', r'>'),
        ('T_AND', r'&&'),
        ('T_OR', r'\|\|'),
        ('T_NOT', r'!'),
        
        # Operadores aritméticos y de asignación
        ('T_ASSIGN', r'='),
        ('T_PLUS', r'\+'),
        ('T_MINUS', r'-'),
        ('T_MUL', r'\*'),
        ('T_DIV', r'/'),
        
        # Puntuación
        ('T_LPAREN', r'\('),
        ('T_RPAREN', r'\)'),
        ('T_LBRACE', r'\{'),
        ('T_RBRACE', r'\}'),
        ('T_LBRACKET', r'\['),
        ('T_RBRACKET', r'\]'),
        ('T_SEMICOLON', r';'),
        ('T_COMMA', r','),
        ('T_COLON', r':'),
        
        # Espacios en blanco (para saltar)
        ('WHITESPACE', r'[ \t]+'),
        ('NEWLINE', r'\n')
    ]

    def __init__(self, code):
        self.code = code
        self.pos = 0
        self.line = 1
        self.column = 1
        self.regex = re.compile('|'.join(f'(?P<{name}>{pattern})' for name, pattern in self.TOKENS_REGEX), re.DOTALL)

    def tokenize(self):
        tokens = []
        while self.pos < len(self.code):
            match = self.regex.match(self.code, self.pos)
            if match:
                type_ = match.lastgroup
                value = match.group(type_)
                
                if type_ == 'NEWLINE':
                    self.line += 1
                    self.column = 1
                elif type_ == 'WHITESPACE' or type_.startswith('COMMENT'):
                    self.column += len(value)
                else:
                    if type_ == 'T_ID' and value in self.KEYWORDS:
                        type_ = self.KEYWORDS[value]
                        
                    if type_ == 'T_STR_LIT':
                        # Guardamos el string sin las comillas dobles
                        value_to_store = value[1:-1]
                    else:
                        value_to_store = value
                        
                    token = Token(type_, value_to_store, self.line, self.column)
                    tokens.append(token)
                    self.column += len(value)
                    
                    # Soporte por si un comentario multilinea contiene saltos de linea interiormente
                    if type_ == 'COMMENT_MULTILINE':
                        newlines = value.count('\n')
                        if newlines > 0:
                            self.line += newlines
                            last_newline_index = value.rfind('\n')
                            self.column = len(value) - last_newline_index

                self.pos = match.end()
            else:
                char = self.code[self.pos]
                raise LexerError(f"Caracter no reconocido '{char}'", self.line, self.column)
                
        # Agregamos el token EOF al final
        tokens.append(Token('T_EOF', 'EOF', self.line, self.column))
        return tokens
