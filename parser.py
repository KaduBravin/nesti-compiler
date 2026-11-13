import ply.lex as lex
import ply.yacc as yacc
from lexer import NestiLexer
from nesti_ast_utils import print_ast
import nesti_ast as ast
import sys 
from semantico import VisitadorSemantico

#TODO perguntar sobre o lineno pq as linhas estão erradas na declaração e OpBin

class NestiParser:

    tokens = NestiLexer.tokens
    start = 'programa'

    def __init__(self):
        self.tem_erro = False
        # module=self informa ao PLY que ele deve procurar as definições da gramática no objeto atual e não no módulo do PLY
        self.parser = yacc.yacc(module=self)


    def p_programa(self, p):
        """
        programa : PROGRAM ID '{' declaracoes_variaveis declaracoes_funcoes comandos '}'
        """
        p[0] = ast.Programa(
            ast.Id(p[2], linha=p.lineno(2)),
            p[4], p[5], p[6], linha=p.lineno(1))

    def p_declaracoes_funcoes(self, p):
        """
        declaracoes_funcoes : declaracoes_funcoes declaracao_funcao 
                            | empty
        """
        if len(p) == 3:
            p[0] = p[1] + [p[2]] 
        else:
            p[0] = []

    def p_declaracao_funcao(self, p):
        """
        declaracao_funcao : FUN ID '(' lista_parametros ')' SETA tipo_retorno '{' declaracoes_variaveis declaracoes_funcoes comandos '}'
        | FUN ID '(' ')' SETA tipo_retorno '{' declaracoes_variaveis declaracoes_funcoes comandos '}'
        """
        if len(p) == 13:
            p[0] = ast.Decl_funcao(
            nome=ast.Id(p[2], linha=p.lineno(2)), 
            tipo_retorno=p[7], 
            variaveis=p[9], 
            funcoes=p[10], 
            comandos=p[11], 
            parametros=p[4], 
            linha=p.lineno(1)
            )
        else: 
            p[0] = ast.Decl_funcao(
            nome=ast.Id(p[2], linha=p.lineno(2)), 
            tipo_retorno=p[6], 
            variaveis=p[8], 
            funcoes=p[9], 
            comandos=p[10], 
            linha=p.lineno(1)
            )

    def p_lista_parametros(self, p):
        """
        lista_parametros : lista_parametros ',' parametro 
                         | parametro
        """
        if len(p) == 4:
            p[0] = p[1] + [p[3]]
        
        else:
            p[0] = [p[1]]

    def p_parametro(self, p):
        """
        parametro : tipo ID
        """
        p[0] = ast.Parametro(
            tipo=p[1],
            nome=ast.Id(p[2], linha=p.lineno(2)), 
            linha=p.lineno(2)
        )

    def p_declaracoes_variaveis(self,p):
        """ 
        declaracoes_variaveis : declaracoes_variaveis declaracao_variavel 
                              | empty
        """
        if len(p) == 3:
            p[0] = p[1] + [p[2]] 
        else:
            p[0] = []

    def p_declaracao_variavel(self,p):
        """ 
        declaracao_variavel : tipo ID ATRIB expressao ';' 
                            | tipo ID ';'
        """
        if len(p) == 6:
            p[0] = ast.Decl_variavel(
                tipo= p[1],
                nome=ast.Id(p[2], linha=p.lineno(2)),
                expr= p[4],
                linha=p.lineno(2)
            )
        else:
            p[0] = ast.Decl_variavel(
                tipo= p[1],
                nome=ast.Id(p[2], linha=p.lineno(2)),
                linha=p.lineno(2)
            )


    def p_tipo(self,p):
        """ 
        tipo : INT 
             | BOOL
        """
        p[0] = p[1]

    def p_tipo_retorno(self,p):
        """ 
        tipo_retorno : INT 
                     | BOOL 
                     | VOID
        """
        p[0] = p[1]

    def p_comandos(self,p):
        """ 
        comandos : comandos comando 
                 | empty
        """
        if len(p) == 3:
            p[0] = p[1] + [p[2]]
        else:
            p[0] = []

    def p_comando(self,p):
        """ 
        comando : atribuicao 
                | condicional 
                | repeticao 
                | retorno 
                | leitura 
                | escrita 
                | chamada_comando
        """
        p[0] = p[1]

    def p_atribuicao(self,p):
        """ 
        atribuicao : ID ATRIB expressao ';' 
        """
        p[0] = ast.Atrib(
            variavel=ast.Id(p[1], linha=p.lineno(1)),
            expressao=p[3],
            linha=p.lineno(1)
        )

    def p_condicional(self,p):
        """ 
        condicional : IF '(' expressao ')' bloco ELSE bloco 
                    | IF '(' expressao ')' bloco
        """
        if len(p) == 8:
            p[0] = ast.Condicional(
                condicao=p[3],
                bloco_if=p[5],
                bloco_else=p[7],
                linha=p.lineno(1)
            )
        else:
             p[0] = ast.Condicional(
                condicao=p[3],
                bloco_if=p[5],
                linha=p.lineno(1)
            )

    def p_repeticao(self,p):
        """ 
        repeticao : WHILE '(' expressao ')' bloco
        """
        p[0] = ast.Repeticao(
            condicao=p[3],
            bloco=p[5],
            linha=p.lineno(1)
        )

    def p_bloco(self,p):
        """ 
        bloco : '{' comandos '}' 
        """
        p[0] = p[2]

    def p_retorno(self,p):
        """ 
        retorno : RETURN expressao ';' 
                | RETURN ';' 
        """
        if len(p) == 4:
            p[0] = ast.Ret(
                retorno= p[2],
                linha=p.lineno(1)
            )
        else:
            p[0] = ast.Ret(
                retorno=None,
                linha=p.lineno(1)
            )

    def p_leitura(self,p):
        """ 
        leitura : READ '(' lista_identificadores ')' ';'
        """
        p[0] = ast.Leitura(ids=p[3],linha=p.lineno(1))

    def p_lista_identificadores(self,p):
        """ 
        lista_identificadores : lista_identificadores ',' ID 
                              | ID
        """
        if len(p) == 4:
            p[0] = p[1] + [ast.Id(p[3], linha=p.lineno(3))]
        else:
            p[0] = [ast.Id(p[1], linha=p.lineno(1))]


    def p_escrita(self,p):
        """ 
        escrita : PRINT '(' lista_expressoes ')' ';'
        """
        p[0] = ast.Escrita(ids=p[3],linha=p.lineno(1))

    def p_lista_expressoes(self,p):
        """ 
        lista_expressoes :  lista_expressoes ',' expressao 
                         | expressao
        """
        if len(p) == 4: 
            p[0] = p[1] + [p[3]]
        else:
            p[0] = [p[1]]

    def p_chamada_comando(self,p):
        """ 
        chamada_comando : chamada ';'
        """
        p[0] = ast.Chamada_Cmd(chamada=p[1], linha=p[1].linha) 

    def p_chamada(self,p):
        """ 
        chamada : ID '(' lista_expressoes ')' 
                | ID '(' ')'
        """
        if len(p) == 5:
            p[0] = ast.Chamada(
                nome= ast.Id(p[1], linha=p.lineno(1)),
                argumentos=p[3],
                linha=p.lineno(1)
            )
        else:
            p[0] = ast.Chamada(
                nome = ast.Id(p[1], linha=p.lineno(1)),
                linha=p.lineno(1)
            )

    def p_expressao(self,p):
        """ 
        expressao : expressao_ou
        """
        p[0] = p[1]

    def p_expressao_ou(self,p):
        """ 
        expressao_ou : expressao_ou DISJUNCAO expressao_e 
                     | expressao_e
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                operador=p[2],
                esquerdo=p[1],
                direito=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]


    def p_expressao_e(self,p):
        """ 
        expressao_e : expressao_e CONJUNCAO expressao_igualdade 
                    | expressao_igualdade
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                operador=p[2],
                esquerdo=p[1],
                direito=p[3],
                linha=p.lineno(2)
            )
        else:
            p[0] = p[1]

    def p_expressao_igualdade(self,p):
        """ 
        expressao_igualdade : expressao_igualdade operador_igualdade expressao_relacional 
                            | expressao_relacional
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                operador=p[2],
                esquerdo=p[1],
                direito=p[3],
                linha=p[1].linha
            )
        else:
            p[0] = p[1]

    def p_operador_igualdade(self,p):
        """ 
        operador_igualdade : IGUAL 
                           | DIFERENCA 
        """
        p[0] = p[1]

    def p_expressao_relacional(self,p):
        """ 
        expressao_relacional : expressao_aditiva operador_relacional expressao_aditiva 
                             | expressao_aditiva 
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                operador=p[2],
                esquerdo=p[1],
                direito=p[3],
                linha=p[1].linha
            )
        else:
            p[0] = p[1]


    def p_operador_relacional(self,p):
        """ 
        operador_relacional : MENOR 
                            | MENOR_IGUAL 
                            | MAIOR 
                            | MAIOR_IGUAL
        """
        p[0] = p[1]

    def p_expressao_aditiva(self,p):
        """ 
        expressao_aditiva : expressao_aditiva operador_aditivo expressao_multiplicativa 
                          | expressao_multiplicativa
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                operador=p[2],
                esquerdo=p[1],
                direito=p[3],
                linha=p[1].linha
            )
        else:
            p[0] = p[1]

    def p_operador_aditivo(self,p):
        """ 
        operador_aditivo : '+' 
                         | MENOS
        """
        p[0] = p[1]

    def p_expressao_multiplicativa(self,p):
        """
        expressao_multiplicativa : expressao_multiplicativa operador_multiplicativo expressao_unaria 
                                 | expressao_unaria
        """
        if len(p) == 4:
            p[0] = ast.OpBin(
                operador=p[2],
                esquerdo=p[1],
                direito=p[3],
                linha=p[1].linha
            )
        else:
            p[0] = p[1]

    def p_operador_multiplicativo(self,p):
        """ 
        operador_multiplicativo : '*' 
                                | '/'
        """
        p[0] = p[1]

    def p_expressao_unaria(self,p):
        """ 
        expressao_unaria : MENOS expressao_unaria 
                         | NEGACAO expressao_unaria 
                         | expressao_primaria
        """
        if len(p) == 3:
            p[0] = ast.OpUnaria(
                operador=p[1],
                direito=p[2],
                linha=p.lineno(1)
            )
        else:
            p[0] = p[1]

    def p_expressao_primaria_num(self,p):
        """
        expressao_primaria : NUM
        """
        p[0] = ast.Num(valor=p[1], linha=p.lineno(1))

    def p_expressao_primaria_id(self,p):
        """
        expressao_primaria : ID
        """
        p[0] = ast.Id(nome=p[1], linha=p.lineno(1))

    def p_expressao_primaria_booleano(self,p):
        """
        expressao_primaria : booleano
        """
        p[0] = p[1]

    
    def p_expressao_primaria_chamada(self,p):
        """
        expressao_primaria : chamada
        """
        p[0] = p[1]
    
    
    def p_expressao_primaria_expressao(self,p):
        """
        expressao_primaria : '(' expressao ')'
        """
        p[0] = p[2]
        

    def p_booleano(self,p):
        """ 
        booleano : TRUE 
                 | FALSE
        """
        p[0] = ast.Bool(
            valor= p[1],
            linha=p.lineno(1)
        )

    # Regra para representar produções vazias
    def p_empty(self, p):
        """
        empty :
        """
        pass

    # Erros sintáticos
    def p_error(self, p):
        self.tem_erro = True

        if p:
            print(f"ERRO SINTÁTICO na linha {p.lineno}: token inesperado {p.value!r}")
        else:
            print("ERRO SINTÁTICO: fim inesperado do arquivo")


    # Função para iniciar a análise sintática
    #TODO ver habilitacao das regras do lineno
    def parse(self, data, lexer):
        self.tem_erro = False
        lexer.input(data)
        return self.parser.parse(lexer=lexer)
# main
if __name__ == '__main__':
    data = sys.stdin.read()

    lexer = NestiLexer()
    parser = NestiParser()

    ast = parser.parse(data, lexer)

    if not lexer.tem_erro and not parser.tem_erro:
        print("Análise léxica e sintática concluída com sucesso!")
        print("\nAST construída:")
        print_ast(ast)
    else:
        print("Análise concluída com erros.")

    semantico = VisitadorSemantico()
    semantico.visita(ast)
    print(f'\n{semantico.tab_simbolos}')