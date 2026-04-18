import sys
from lexer import Lexer, LexerError
from parser_ast import Parser, ParserError
from semantic import SemanticAnalyzer, SemanticError
from codegen import CodeGenerator, TACInterpreter

def compile_and_run(filepath):
    print(f"=== COMPILANDO ARCHIVO: {filepath} ===\n")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            source_code = f.read()
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{filepath}'")
        return

    # 1. Análisis Léxico
    print("-> FASE 1: Análisis Léxico")
    try:
        lexer = Lexer(source_code)
        tokens = lexer.tokenize()
        print(f"   [OK] {len(tokens)} tokens generados.")
    except LexerError as e:
        print(f"   [ERROR LÉXICO] {e}")
        return

    # 2. Análisis Sintáctico
    print("-> FASE 2: Análisis Sintáctico")
    try:
        parser = Parser(tokens)
        ast = parser.parse()
        print("   [OK] AST generado exitosamente.")
    except ParserError as e:
        print(f"   [ERROR SINTÁCTICO] {e}")
        return

    # 3. Análisis Semántico
    print("-> FASE 3: Análisis Semántico")
    try:
        semantic = SemanticAnalyzer()
        semantic.analyze(ast)
        print("   [OK] AST validado semánticamente. Tipos y variables correctos.")
    except SemanticError as e:
        print(f"   [ERROR SEMÁNTICO] {e}")
        return

    # 4. Generación de Código Intermedio
    print("-> FASE 4: Generación de Código Intermedio (TAC)")
    codegen = CodeGenerator()
    tac = codegen.generate(ast)
    print("   [OK] Código de Tres Direcciones generado.")
    print("\n--- Tabla TAC (Primeras instrucciones opcionales de ver) ---")
    for i, t in enumerate(tac):
        print(f"{i:03d} | {t}")
    print("-----------------------------------------------------------\n")

    # 5. Ejecución (Código Objeto Vía Intérprete TAC)
    print("-> FASE 5: Ejecución del Código Objeto")
    interpreter = TACInterpreter(tac)
    interpreter.run()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python main.py <archivo.txt>")
    else:
        compile_and_run(sys.argv[1])
