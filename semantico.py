from __future__ import annotations
from dataclasses import dataclass

#TODO: precisa ver sobre o deslocamento para fazer a geração de código

@dataclass
class Simbolo:
    categoria: Categoria
    deslocamento: int | None = None
    tipo: Tipo | None = None
    tipo_retorno: Tipo | None = None
    params: list[str] | None = None
    qntd_params: int | None = None  

class Categoria:
    PROGRAM = 'program'
    VAR = 'var'
    PARAM = 'param'
    FUNC = 'func'

class Tipo:
    INT = 'int'
    BOOL = 'bool'
    VOID = 'void'

class TabSimbolos:
    def __init__(self):
        self.escopos = [{}]
        self.nivel = 0    

    def verifica_mesmo_nome(self, nome: str) -> bool:
        if nome in self.escopos[-1]:
            return False
        return True
    
    # coloca um símbolo na tabela
    def instalar(self, nome: str, simbolo: Simbolo):
        if self.verifica_mesmo_nome(nome):
            self.escopos[-1][nome] = simbolo
            return True
        else:
            return False
    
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

    # fecha o escopo diminuindo um nível
    def sair_escopo(self):
        self.escopos.pop()
        self.nivel -= 1

    def __str__(self):
        linhas = ["["]
        for nivel, escopo in enumerate(self.escopos):
            linhas.append(f"    {escopo!r},  # Nível {nivel}")
        linhas.append("]")
        return "\n".join(linhas)

class Visitador:
    def visita(self, no): 
        if no is None:
            return
        nome_metodo = f'visita_{type(no).__name__}'
        visitador = getattr(self, nome_metodo, self.visita_padrao)
        return visitador(no)

    def visita_padrao(self, no):
        raise NotImplementedError(f'Visita não implementada: {type(no).__name__}')

class VisitadorSemantico(Visitador):
    def __init__(self):
        self.tab_simbolos = TabSimbolos()
        self.deslocamento = 0
        self.funcao_atual = None

    def visita_Programa(self, no):
        """
        Função que visita o nó do programa, criando um símbolo para o programa e instalando-o na tabela de símbolos. 
        Em seguida, visita o bloco do programa.
        """
        s_programa = Simbolo(categoria=Categoria.PROGRAM)
        self.tab_simbolos.instalar(no.nome.nome, s_programa)
        no.nome.simbolo = s_programa

        self._visita_bloco(no)

    def _visita_bloco(self, no):
        for decl_var in no.variaveis:
            self.visita(decl_var)

        for decl_func in no.funcoes:
            self.visita(decl_func)
            
        for cmd in no.comandos:
            self.visita(cmd)

    def visita_Decl_variavel(self, no):
        s_variavel = Simbolo(categoria=Categoria.VAR, tipo=no.tipo)

        instalou = self.tab_simbolos.instalar(no.nome.nome, s_variavel) 
    
        if not instalou:
            print(f"[Erro - Linha: {no.linha}] - Variável '{no.nome.nome}' já declarada no escopo atual.")
            return 
        
        no.nome.simbolo = s_variavel
        #TODO: verificar se a atrib desse tipo está duplicado - colocar no visita ID
        no.nome.tipo = no.tipo
       
        if no.expr is not None:   
            self.visita(no.expr)
            if no.tipo != no.expr.tipo: #verifica se os tipos são compatíveis
                print(f"[Erro - Linha: {no.linha}] - Tipos incompatíveis na atribuição.")
                         
            
    def visita_Decl_funcao(self, no):
        tipos_params, qntd_params = self._processa_parametros(no)
        s_funcao = Simbolo(categoria=Categoria.FUNC, tipo_retorno=no.tipo_retorno, params=tipos_params, qntd_params=qntd_params)
        
        instalou = self.tab_simbolos.instalar(no.nome.nome, s_funcao)

        if not instalou:
            print(f"[Erro - Linha: {no.linha}] - Função '{no.nome.nome}' já declarada no escopo atual.")
            return
          

        no.nome.simbolo = s_funcao
        funcao_anterior = self.funcao_atual
        self.funcao_atual = s_funcao
        
        self.tab_simbolos.abre_escopo()

        if qntd_params > 0:
            for param in no.parametros:
                self.visita(param)
        self._visita_bloco(no)

        self.tab_simbolos.sair_escopo()
        self.funcao_atual = funcao_anterior

    def _processa_parametros(self, no):
        tipos_params = []
        if no.parametros:
            for param in no.parametros:
                tipos_params.append(param.tipo)
        return tipos_params, len(tipos_params)

    def visita_Parametro(self, no):
        simbolo = Simbolo(categoria=Categoria.PARAM, tipo=no.tipo)
        instalou = self.tab_simbolos.instalar(no.nome.nome, simbolo)
        if not instalou:
            print(f"[Erro - Linha: {no.linha}] - Parâmetro '{no.nome.nome}' já declarado no escopo atual.")
            return
        
        no.nome.simbolo = simbolo
        #TODO
        no.nome.tipo = no.tipo
        
    
    def visita_Atrib(self, no):
        #busca a variável na TS pra ver se ela existe
        simbolo = self.tab_simbolos.buscar(no.variavel.nome)
        if simbolo is None: #erro se não tiver sido declarada
            print(f"[Erro - Linha: {no.linha}] - Variável '{no.variavel.nome}' não declarada.")
            return
        
        if simbolo.categoria not in (Categoria.VAR, Categoria.PARAM): #se nao é var nem param da erro
            print(f"[Erro - Linha: {no.linha}] - '{no.variavel.nome}' não é um identificador atribuível.")
            return 
        
        self.visita(no.expressao)#visita a expressão que será atribuída (depois do =)

        no.variavel.simbolo = simbolo
        no.variavel.tipo = simbolo.tipo

        if no.variavel.tipo != no.expressao.tipo: #verifica se os tipos são compatíveis
            print(f"[Erro - Linha: {no.linha}] - Tipos incompatíveis na atribuição.")
            return

    def visita_OpUnaria(self, no):
        self.visita(no.direito)
        if no.operador == "-":
            tipo_esperado = Tipo.INT
        else:
            tipo_esperado = Tipo.BOOL

        if no.direito.tipo != tipo_esperado:
            print(f"[Erro - Linha: {no.linha}] - operador '{no.operador}' - O tipo esperado é {tipo_esperado} - recebeu {no.direito.tipo}")
            return 

        no.tipo = tipo_esperado


    def visita_OpBin(self, no):
        self.visita(no.esquerdo)
        self.visita(no.direito)
        tipo_resultante = self._verifica_tipo_bin(no.operador, no.esquerdo.tipo, no.direito.tipo, no.linha) # Verifica os tipos e define o tipo resultante
        no.tipo = tipo_resultante


    def _verifica_tipo_bin(self, operador, tipo_esq, tipo_dir, linha):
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
            #TODO
            tipo_esperado = "Dois INT ou dois BOOL"
            if tipo_esq == tipo_dir in (Tipo.INT, Tipo.BOOL):
                tipo_resultante = Tipo.BOOL

        elif operador in ('&&', '||'): #lógicas
            tipo_esperado = Tipo.BOOL
            if tipo_esq == tipo_esperado and tipo_dir == tipo_esperado:
                tipo_resultante = Tipo.BOOL

        if tipo_resultante is None:
            print(f"[Erro - Linha: {linha}] - Tipos incompatíveis para o operador '{operador}' - O tipo esperado é {tipo_esperado} - recebidos {tipo_esq} e {tipo_dir}")
            return 
        
        return tipo_resultante


    def visita_Num(self, no):
        no.tipo = Tipo.INT


    def visita_Bool(self, no):
        no.tipo = Tipo.BOOL

    def visita_Id(self, no):
        #busca a variável na TS pra ver se ela existe
        simbolo = self.tab_simbolos.buscar(no.nome)
        if simbolo is None: #erro se não tiver sido declarada
            print(f"[Erro - Linha: {no.linha}] - Variável '{no.nome}' não declarada.")
            return

        if simbolo.categoria not in (Categoria.VAR, Categoria.PARAM): #se nao é var nem param da erro
            print(f"[Erro - Linha: {no.linha}] - '{no.nome}' não é uma variável ou um parâmetro.")
            return 
        
        no.simbolo = simbolo
        no.tipo = simbolo.tipo


    def visita_Escrita(self, no):
        for expr in no.ids:
            self.visita(expr)


    def visita_Leitura(self, no):
        for id in no.ids:
            self.visita(id)

    def _verifica_condicao(self, no):
        self.visita(no.condicao)
        if no.condicao.tipo != Tipo.BOOL:
            print(f"[Erro - Linha: {no.linha}] - A condição deve ser do tipo BOOL.")


    def visita_Repeticao(self, no):
        self._verifica_condicao(no)
        for cmd in no.bloco:
            self.visita(cmd)


    def visita_Condicional(self, no):
        self._verifica_condicao(no)
        for cmd in no.bloco_if:
            self.visita(cmd)

        if no.bloco_else is not None:
            for cmd in no.bloco_else:
                self.visita(cmd)


    def _verifica_chamada(self, no):
        # busca a variável na TS pra ver se ela existe
        simbolo = self.tab_simbolos.buscar(no.nome.nome)
        if simbolo is None: # erro se não tiver sido declarada
            print(f"[Erro - Linha: {no.linha}] - Função '{no.nome.nome}' não declarada.")
            return False

        if simbolo.categoria != Categoria.FUNC:
            print(f"[Erro - Linha: {no.linha}] - A chamada para {no.nome.nome} não corresponde a uma função.")
            return False

        no.nome.simbolo = simbolo

        argumentos = []
        if no.argumentos != None: 
            argumentos = no.argumentos

        qntd_argumentos = len(argumentos)

        if qntd_argumentos != simbolo.qntd_params:
            print(f"[Erro - Linha: {no.linha}] - Função {no.nome.nome} esperava {simbolo.qntd_params} parâmetros  e recebeu {qntd_argumentos}.")
            return False

        if not self._verifica_argumentos(argumentos,simbolo.params):
            return False 

        no.tipo = simbolo.tipo_retorno
        return True


    def visita_Chamada_Cmd(self, no):
        self._verifica_chamada(no.chamada)


    def visita_Chamada(self, no):
        if not self._verifica_chamada(no):
            return 
        
        if no.tipo == Tipo.VOID:
            print(f"[Erro - Linha: {no.linha}] - Função {no.nome.nome} do tipo VOID não pode ser utilizada em expressão.")
            return

    def _verifica_argumentos(self, argumentos, tipo_params):
        resposta = True
        for i in range(len(argumentos)):
            arg = argumentos[i]
            tipo_param = tipo_params[i]
            self.visita(arg)

            if arg.tipo != tipo_param:
                print(f"[Erro - Linha: {arg.linha}] - Argumento {i + 1} - {arg.tipo} deveria ser do tipo {tipo_param}.")
                resposta = False
        return resposta

    def visita_Ret(self, no):
        if self.funcao_atual is None:
            print(f"[Erro - Linha: {no.linha}] - Comando 'return' fora de função.")
            return
        
        if self.funcao_atual.tipo_retorno == Tipo.VOID and no.retorno is not None:
            print(f"[Erro - Linha: {no.linha}] - Função do tipo VOID não deve retornar valor.")
            return
        
        self.visita(no.retorno)
        if no.retorno is not None:
            if self.funcao_atual.tipo_retorno != no.retorno.tipo:
                print(f"[Erro - Linha: {no.linha}] - Tipo de retorno da função '{self.funcao_atual.tipo_retorno}' não corresponde ao tipo do valor retornado '{no.retorno.tipo}'.")
                return
        else:
            if self.funcao_atual.tipo_retorno != Tipo.VOID:
                print(f"[Erro - Linha: {no.linha}] - Função '{self.funcao_atual.tipo_retorno}' deve retornar um valor.")
                return
        



        
