from __future__ import annotations
import n_ast as ast
from defs import Visitador, Simbolo, Categoria, Tipo

#TODO: precisa ver sobre o deslocamento para fazer a geração de código


class TabSimbolos:
    def __init__(self):
        self.escopos = [{}]
        self.nivel = 0    
        self.deslocamento = 0

    # coloca um símbolo na tabela
    def instalar(self, nome: str, simbolo: Simbolo):
        if nome in self.escopos[-1]:
            return False
    
        self.escopos[-1][nome] = simbolo
        return True

    
    # busca o símbolo na tabela
    def buscar(self, nome:str) -> Simbolo | None:
        for escopo in reversed(self.escopos):
            if nome in escopo:
                return escopo[nome]


    # retira o símbolo da tabela
    def remover(self, nome: str):
        for escopo in reversed(self.escopos):
            if nome in escopo:
                del escopo[nome]
                return


    # abre o escopo aumentando um nível
    def abre_escopo(self):
        self.escopos.append({})
        self.nivel += 1
        self.deslocamento = 0

    # fecha o escopo diminuindo um nível
    def sair_escopo(self):
        self.escopos.pop()
        self.nivel -= 1


    # função auxiliar para imprimir a tabela de símbolos
    def __str__(self):
        linhas = ["["]
        for nivel, escopo in enumerate(self.escopos):
            linhas.append(f"    {escopo!r},  # Nível {nivel}")
        linhas.append("]")
        return "\n".join(linhas)


class VisitadorSemantico(Visitador):
    def __init__(self):
        self.tab_simbolos = TabSimbolos()
        self.erros = []
        self.funcao_atual = None

    def erro(self, linha: int, mensagem: str):
        self.erros.append(f"[Erro - Linha: {linha}] - {mensagem}")

    def analisar(self, programa: ast.Programa):
        self.tab_simbolos = TabSimbolos()
        self.funcao_atual = None
        self.erros.clear()
        if programa is None:
            self.erro(0, "AST ausente")
            return False
        self.visita(programa)
        return not self.erros
        

    # função que inicia a análise semântica do programa
    def visita_Programa(self, no: ast.Programa):
        s_programa = Simbolo(categoria=Categoria.PROGRAM)
        self.tab_simbolos.instalar(no.id.nome, s_programa)
        self._vincula_simbolo(no.id, s_programa)

        self._visita_bloco(no)


    # método para visitar variáveis, funções e comandos respectivamente
    def _visita_bloco(self, no: ast.Programa | ast.Decl_funcao):
        for decl_var in no.variaveis:
            self.visita(decl_var)

        #Armazena a quantidade de variáveis locais
        no.id.simbolo.qntd_var_locais = self.tab_simbolos.deslocamento

        for decl_func in no.funcoes:
            self.visita(decl_func)
            
        for cmd in no.comandos:
            self.visita(cmd)

    def _confere_tipo(self,expr: ast.Expr, esperado: str, mensagem: str) -> bool:
        if expr.tipo is None:
            return False

        if expr.tipo != esperado:
            self.erro(expr.linha, mensagem)
            return False

        return True


    def visita_Decl_variavel(self, no: ast.Decl_variavel):
        escopo_atual = self.tab_simbolos.nivel
        deslocamento = self.tab_simbolos.deslocamento 
        s_variavel = Simbolo(categoria=Categoria.VAR, tipo=no.tipo, escopo=escopo_atual, deslocamento=deslocamento)


        instalou = self.tab_simbolos.instalar(no.id.nome, s_variavel)
        if not instalou:
            self.erro(no.linha, f"{no.id.nome} já declarada no escopo atual.")
            return 
        
        #Atualiza o deslocamento das variaveis
        self.tab_simbolos.deslocamento += 1
        
        self._vincula_simbolo(no.id, s_variavel)

        if no.expr is not None: 
            self.visita(no.expr)
            self._confere_tipo(no.expr, no.tipo, "Tipos incompatíveis na inicialização.")


    def visita_Decl_funcao(self, no: ast.Decl_funcao):
        tipos_params, qntd_params = self._processa_parametros(no)
        s_funcao = Simbolo(categoria=Categoria.FUNC, 
                           tipo_retorno=no.tipo_retorno, 
                           params=tipos_params, 
                           qntd_params=qntd_params,
                           escopo=self.tab_simbolos.nivel)
        
        instalou = self.tab_simbolos.instalar(no.id.nome, s_funcao)
        if not instalou:
            self.erro(no.linha, f"Função '{no.id.nome}' já declarada no escopo atual.")
            return
          
        self._vincula_simbolo(no.id, s_funcao)
        funcao_anterior = self.funcao_atual
        self.funcao_atual = s_funcao
        
        self.tab_simbolos.abre_escopo()


        if qntd_params > 0:
            self.tab_simbolos.deslocamento = -5 
            for param in no.parametros:
                if self.visita(param):
                    self.tab_simbolos.deslocamento -= 1


        self.tab_simbolos.deslocamento = 0
        # visita todo o corpo da função 
        self._visita_bloco(no)

        if s_funcao.tipo_retorno != Tipo.VOID and not s_funcao.tem_retorno:
            self.erro(no.linha, f"Função {no.id.nome} deve retornar um valor do tipo {s_funcao.tipo_retorno}")

        self.tab_simbolos.sair_escopo()
        self.funcao_atual = funcao_anterior


    # processa todos os parametros, retornando a quantidade de param e o seus respectivos tipos
    def _processa_parametros(self, no: ast.Decl_funcao):
        tipos_params = []
        if no.parametros:
            for param in no.parametros:
                tipos_params.append(param.tipo)
        return tipos_params, len(tipos_params)


    def visita_Parametro(self, no: ast.Parametro):
        escopo_atual = self.tab_simbolos.nivel
        deslocameno = self.tab_simbolos.deslocamento
        s_parametro = Simbolo(categoria=Categoria.PARAM, tipo=no.tipo, escopo=escopo_atual, deslocamento=deslocameno)

        instalou = self.tab_simbolos.instalar(no.id.nome, s_parametro)
        if not instalou:
            self.erro(no.linha, f"Parâmetro '{no.id.nome}' já declarado no escopo atual.")
            return False
        
        self._vincula_simbolo(no.id, s_parametro)

        return True
        
    
    def visita_Atrib(self, no: ast.Atrib):
        # busca a variável na TS pra ver se ela existe
        existe_id = self.visita(no.id)
    
        # visita a expressão que será atribuída (depois do =)
        self.visita(no.expressao) 

        # verifica se os tipos são compatíveis
        return (existe_id and self._confere_tipo(no.expressao, no.id.tipo, "Tipos incompatíveis na atribuição."))


    def visita_OpUnaria(self, no: ast.OpUnaria):
        self.visita(no.direito)

        if no.operador == "-":
            tipo_esperado = Tipo.INT
        else:
            tipo_esperado = Tipo.BOOL

        if self._confere_tipo(no.direito, tipo_esperado, f"Operador '{no.operador}' exige {tipo_esperado}."):
            no.tipo = tipo_esperado


    def visita_OpBin(self, no: ast.OpBin):
        self.visita(no.esquerdo)
        self.visita(no.direito)
        
        tipo_resultante = self._verifica_tipo_bin(no.operador, no.esquerdo.tipo, no.direito.tipo, no.linha) # Verifica os tipos e define o tipo resultante
        no.tipo = tipo_resultante


    def _verifica_tipo_bin(self, operador, tipo_esq, tipo_dir, linha):
        # no caso de algum dos operadores não ter sido declarado
        if tipo_esq is None or tipo_dir is None:
            return None 
        
        tipo_resultante = None

        if operador in ('+', '-', '*', '/'): #ops aritméticas
            tipo_esperado = Tipo.INT
            if tipo_esq == tipo_esperado and tipo_dir == tipo_esperado:
                tipo_resultante = Tipo.INT
            
        elif operador in ('<', '>', '<=', '>='): #ops relacionais
            tipo_esperado = Tipo.INT
            if tipo_esq == tipo_esperado and tipo_dir == tipo_esperado:
                tipo_resultante = Tipo.BOOL

        elif operador in ('==', '!='): #igualdade
            tipo_esperado = "Dois operandos INT ou dois BOOL"
            if tipo_esq == tipo_dir in (Tipo.INT, Tipo.BOOL):
                tipo_resultante = Tipo.BOOL

        elif operador in ('&&', '||'): #lógicas
            tipo_esperado = Tipo.BOOL
            if tipo_esq == tipo_esperado and tipo_dir == tipo_esperado:
                tipo_resultante = Tipo.BOOL

        if tipo_resultante is None:
            self.erro(linha, f"Tipos incompatíveis para o operador '{operador}' - O tipo esperado é {tipo_esperado} - recebidos {tipo_esq} e {tipo_dir}")
            return 
        
        return tipo_resultante


    def visita_Num(self, no: ast.Num):
        no.tipo = Tipo.INT


    def visita_Bool(self, no: ast.Bool):
        no.tipo = Tipo.BOOL


    def _vincula_simbolo(self, id: ast.Id, simbolo: Simbolo):
        id.simbolo = simbolo
        id.tipo = simbolo.tipo

    
    def visita_Id(self, no: ast.Id):
        simbolo = self.tab_simbolos.buscar(no.nome)

        # erro se não tiver sido declarado
        if simbolo is None: 
            self.erro(no.linha, f"Variável '{no.nome}' não declarada.")
            return False

        # se o id não é variável e nem parâmetro
        if simbolo.categoria not in (Categoria.VAR, Categoria.PARAM): 
            self.erro(no.linha, f"{no.nome}' não é uma variável ou um parâmetro.")
            return False
        
        self._vincula_simbolo(no, simbolo)
        return True


    def visita_Escrita(self, no: ast.Escrita):
        for expr in no.exprs:
            self.visita(expr)


    def visita_Leitura(self, no: ast.Leitura):
        for id in no.ids:
            self.visita(id)


    def _verifica_condicao(self, no: ast.Condicional | ast.Repeticao):
        self.visita(no.condicao)
        self._confere_tipo(no.condicao, Tipo.BOOL, "A condição deve ser do tipo bool.")


    def visita_Repeticao(self, no: ast.Repeticao):
        self._verifica_condicao(no)
        for cmd in no.bloco:
            self.visita(cmd)


    def visita_Condicional(self, no: ast.Condicional):
        self._verifica_condicao(no)

        for cmd in no.bloco_if:
            self.visita(cmd)

        if no.bloco_else is not None:
            for cmd in no.bloco_else:
                self.visita(cmd)


    def _verifica_chamada(self, no: ast.Chamada):
        # busca a variável na TS pra ver se ela existe
        simbolo = self.tab_simbolos.buscar(no.id.nome)

        # erro se a função não tiver sido declarada
        if simbolo is None: 
            self.erro(no.linha, f"Função '{no.id.nome}' não declarada.")
            return False

        if simbolo.categoria != Categoria.FUNC:
            self.erro(no.linha, f"A chamada para {no.id.nome} não corresponde a uma função.")
            return False

        self._vincula_simbolo(no.id, simbolo)

        argumentos = []
        if no.argumentos is not None: 
            argumentos = no.argumentos

        qntd_argumentos = len(argumentos)

        #TODO: ver se retorna direto ou se analisa se tem erro em cada argumento
        if qntd_argumentos != simbolo.qntd_params:
            self.erro(no.linha, f"Função {no.id.nome} esperava {simbolo.qntd_params} parâmetros e recebeu {qntd_argumentos}.")
            return False

        if not self._verifica_argumentos(argumentos,simbolo.params):
            return False 

        no.tipo = simbolo.tipo_retorno
        return True


    def visita_Chamada_Cmd(self, no: ast.Chamada_Cmd):
        self._verifica_chamada(no.chamada)


    def visita_Chamada(self, no: ast.Chamada):
        if not self._verifica_chamada(no):
            return 
        
        if no.tipo == Tipo.VOID:
            self.erro(no.linha, f"Função {no.id.nome} do tipo VOID não pode ser utilizada em expressão.")
            return


    def _verifica_argumentos(self, argumentos, tipo_params):
        resposta = True
        for i in range(len(argumentos)):
            arg = argumentos[i]
            tipo_param = tipo_params[i]

            self.visita(arg)
            if not self._confere_tipo(arg, tipo_param, f"Argumento {i + 1} deve ser do tipo {tipo_param}."):
                resposta = False
        return resposta


    def visita_Ret(self, no: ast.Ret):
        if self.funcao_atual is None:
            self.erro(no.linha, f"Comando 'return' fora de função.")
            return

        self.funcao_atual.tem_retorno = True  # marca que a função tem um retorno
        tipo_esperado = self.funcao_atual.tipo_retorno
        
        if no.retorno is None:
            if tipo_esperado != Tipo.VOID:
                self.erro(no.linha, f"O return precisa de um valor do tipo {tipo_esperado}.")
            return

        if tipo_esperado == Tipo.VOID:
            self.erro(no.linha, "Função void deve usar return sem valor.")
            return

        self.visita(no.retorno)
        self._confere_tipo(no.retorno, tipo_esperado, f"O retorno deve ser do tipo {tipo_esperado}.")
        



        
