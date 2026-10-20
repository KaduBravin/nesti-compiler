import sys
import ply.lex as lex

class NestiLexer:

    # Palavras reservadas
    reserved = {
        'program':  'PROGRAM',
        'fun':      'FUN',
        'int':      'INT',
        'bool':     'BOOL',
        'void':     'VOID',
        'if':       'IF',
        'else':     'ELSE',
        'while':    'WHILE',
        'return':   'RETURN',
        'read':     'READ',
        'print':    'PRINT',
        'true':     'TRUE',
        'false':    'FALSE',

    }

    # Tokens nomeados
    tokens = (
        'NUM',
        'ID',
        'ATRIB',
        'MAIOR',
        'MAIOR_IGUAL',
        'MENOR',
        'MENOR_IGUAL',
        'NEGACAO',
        'DIFERENCA',
        'DISJUNCAO',
        'CONJUNCAO',
        'IGUAL',
        'SETA',
        'MENOS',
    ) + tuple(reserved.values())

    # Tokens literais
    literals = ['+', '*', '/', '(', ')',';', ',', '{', '}']

    # Regras simples
    t_IGUAL = r'=='
    t_ATRIB = r'='
    t_MAIOR_IGUAL = r'>='
    t_MAIOR = r'>'
    t_MENOR_IGUAL = r'<='
    t_MENOR = r'<'
    t_DIFERENCA = r'!='
    t_NEGACAO = r'!'
    t_DISJUNCAO = r'\|\|'
    t_CONJUNCAO = r'&&'
    t_SETA = r'->'
    t_MENOS = r'-'

    # Espaços e tabulações
    t_ignore = ' \t'

    def __init__(self):
        self.tem_erro = False
        self.lexer = lex.lex(module=self)

    # Números
    def t_NUM(self, t):
        r'\d+'
        t.value = int(t.value)
        return t

    # Identificadores e palavras reservadas
    def t_ID(self, t):
        r'[a-zA-Z][a-zA-Z0-9_]*'
        t.type = self.reserved.get(t.value, 'ID')
        return t

    # Quebras de linha
    def t_newline(self, t):
        r'\n+'
        t.lexer.lineno += len(t.value)

    # Comentários
    def t_COMMENT(self, t):
        r'//[^\n]*'
        pass

    # Erros léxicos
    def t_error(self, t):
        self.tem_erro = True
        print(f"ERRO LÉXICO na linha {t.lineno}: símbolo ilegal {t.value[0]!r}")
        t.lexer.skip(1)

    # Entrada do programa-fonte
    def input(self, data):
        self.tem_erro = False
        self.lexer.lineno = 1
        self.lexer.input(data)

    # Retorna próximo token
    def token(self):
        return self.lexer.token()

# main
if __name__ == '__main__':
    data = sys.stdin.read()

    lexer = NestiLexer()
    lexer.input(data)

    while True:
        token = lexer.token()
        if token is None:
            break

        print(f"Linha {token.lineno}: {token.type} ({token.value!r})")

    if lexer.tem_erro:
        print("Análise léxica concluída com erros.")
    else:
        print("Análise léxica concluída com sucesso!")