import ply.lex as lex
import ply.yacc as yacc
from lexer import NestiLexer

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
        pass

    def p_declaracoes_funcoes(self, p):
        """
        declaracoes_funcoes : declaracoes_funcoes declaracao_funcao | empty
        """
        pass

    def p_declaracao_funcao(self, p):
        """
        declaracao_funcao : FUN ID '(' lista_parametros ')' SETA tipo_retorno '{' declaracoes_variaveis declaracoes_funcoes comandos '}'
        | FUN ID '(' ')' SETA tipo_retorno '{' declaracoes_variaveis declaracoes_funcoes comandos '}'
        """
        pass

    def p_lista_parametros(self, p):
        """
        lista_parametros : lista_parametros ',' parametro | parametro
        """
        pass

    def p_parametro(self, p):
        """
        parametro : tipo ID
        """
        pass

    def p_declaracoes_variaveis(self,p):
        """ 
        declaracoes_variaveis : declaracoes_variaveis declaracao_variavel | empty
        """
        pass

    def p_declaracao_variavel(self,p):
        """ 
        declaracao_variavel: tipo ID ATRIB expressao ';' | tipo ID ';'
        """
        pass

    def p_tipo(self,p):
        """ 
        tipo : INT | BOOL
        """
        pass

    def p_tipo_retorno(self,p):
        """ 
        tipo_retorno : INT | BOOL | VOID
        """
        pass

    def p_comandos(self,p):
        """ 
        comandos : comandos comando | empty
        """
        pass

    def p_comando(self,p):
        """ 
        comando : atribuicao | condicional | repeticao | retorno | leitura | escrita | chamada_comando
        """
        pass

    def p_atribuicao(self,p):
        """ 
        atribuicao : ID ATRIB expressao ';' 
        """
        pass

    def p_condicional(self,p):
        """ 
        condicional : IF '(' expressao ')' bloco ELSE bloco | IF '(' expressao ')' bloco
        """
        pass

    def p_repeticao(self,p):
        """ 
        repeticao : WHILE '(' expressao ')' bloco
        """
        pass

    def p_bloco(self,p):
        """ 
        bloco : '{' comandos '}' 
        """
        pass

    def p_retorno(self,p):
        """ 
        retorno : RETURN expressao ';' | RETURN ';' 
        """
        pass

    def p_leitura(self,p):
        """ 
        leitura : READ '(' lista_identificadores ')' ';'
        """
        pass

    def p_lista_identificadores(self,p):
        """ 
        lista_identificadores : lista_identificadores ',' ID | ID
        """
        pass

    def p_escrita(self,p):
        """ 
        escrita : PRINT '(' lista_expressoes ')' ';'
        """
        pass

    def p_lista_expressoes(self,p):
        """ 
        lista_expressoes :  lista_expressoes ',' expressao | expressao
        """
        pass

    def p_chamada_comando(self,p):
        """ 
        chamada_comando : chamada ';'
        """
        pass

    def p_chamada(self,p):
        """ 
        chamada : ID '(' lista_expressoes ')' | ID '(' ')'
        """
        pass

    def p_expressao(self,p):
        """ 
        expressao : expressao_ou
        """
        pass

    def p_expressao_ou(self,p):
        """ 
        expressao_ou : expressao_ou DISJUNCAO expressao_e | expressao_e
        """
        pass

    def p_expressao_e(self,p):
        """ 
        expressao_e : expressao_e CONJUNCAO expressao_igualdade | expressao_igualdade
        """
        pass

    def p_expressao_igualdade(self,p):
        """ 
        expressao_igualdade : expressao_igualdade operador_igualdade expressao_relacional | expressao_relacional
        """
        pass

    def p_operador_igualdade(self,p):
        """ 
        operador_igualdade : IGUAL | DIFERENCA 
        """
        pass

    def p_expressao_relacional(self,p):
        """ 
        expressao_relacional : expressao_aditiva operador_relacional expressao_aditiva | expressao_aditiva 
        """
        pass

    def p_operador_relacional(self,p):
        """ 
        operador_relacional : MENOR | MENOR_IGUAL | MAIOR | MAIOR_IGUAL
        """
        pass

    def p_expressao_aditiva(self,p):
        """ 
        expressao_aditiva : expressao_aditiva operador_aditivo expressao_multiplicativa | expressao_multiplicativa
        """
        pass

    def p_operador_aditivo(self,p):
        """ 
        operador_aditivo : '+' | MENOS
        """
        pass

    def p_expressao_multiplicativa(self,p):
        """
        expressao_multiplicativa : expressao_multiplicativa operador_multiplicativo expressao_unaria | expressao_unaria
        """
        pass

    def p_operador_multiplicativo(self,p):
        """ 
        operador_multiplicativo : '*' | '/'
        """
        pass

    def p_expressao_unaria(self,p):
        """ 
        expressao_unaria : MENOS expressao_unaria | NEGACAO expressao_unaria | expressao_primaria
        """
        pass

    def p_expressao_primaria(self,p):
        """ 
        expressao_primaria : NUM | booleano | ID | chamada |'(' expressao ')'
        """
        pass

    def p_booleano(self,p):
        """ 
        booleano : TRUE | FALSE
        """
        pass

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
    def parse(self, data, lexer):
        self.tem_erro = False
        lexer.input(data)
        return self.parser.parse(lexer=lexer)
