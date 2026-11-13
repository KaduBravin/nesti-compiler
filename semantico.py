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
        no.nome.simbolo = s_variavel
        
        instalou = self.tab_simbolos.instalar(no.nome.nome, s_variavel) 
        if not instalou:
            print(f"[Erro - Linha: {no.linha}] - Variável '{no.nome.nome}' já declarada no escopo atual.")
        
        no.nome.tipo = no.tipo

    def visita_Decl_funcao(self, no):
        tipos_params, qntd_params = self._processa_parametros(no)
        s_funcao = Simbolo(categoria=Categoria.FUNC, tipo_retorno=no.tipo_retorno, params=tipos_params, qntd_params=qntd_params)
        
        no.nome.simbolo = s_funcao
        instalou = self.tab_simbolos.instalar(no.nome.nome, s_funcao)
        if not instalou:
            print(f"[Erro - Linha: {no.linha}] - Função '{no.nome.nome}' já declarada no escopo atual.")
        
        self.tab_simbolos.abre_escopo()
        if qntd_params > 0:
            for param in no.parametros:
                self.visita(param)
        self._visita_bloco(no)
        self.tab_simbolos.sair_escopo()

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
        no.nome.simbolo = simbolo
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
        
        no.variavel.simbolo = simbolo
        no.variavel.tipo = simbolo.tipo
        self.visita(no.expressao)#visita a expressão que será atribuída (depois do =)
        if no.variavel.tipo != no.expressao.tipo: #verifica se os tipos são compatíveis
            print(f"[Erro - Linha: {no.linha}] - Tipos incompatíveis na atribuição.")

    def visita_OpBin (self, no):
        self.visita(no.esquerdo)
        self.visita(no.direito)
        tipo_resultante = self._verifica_tipo_bin(no.operador, no.esquerdo.tipo, no.direito.tipo, no.linha) # Verifica os tipos e define o tipo resultante
        no.tipo = tipo_resultante

    def _verifica_tipo_bin(self, operador, tipo_esq, tipo_dir, linha):
        if operador in ('+', '-', '*', '/'): #ops aritméticas
            if tipo_esq == Tipo.INT and tipo_dir == Tipo.INT:
                return Tipo.INT
        elif operador in ('<', '>', '<=', '>='): #ops relacionais
            if tipo_esq == Tipo.INT and tipo_dir == Tipo.INT:
                return Tipo.BOOL
        elif operador in ('==', '!='): #igualdade
            if tipo_esq == tipo_dir:
                return Tipo.BOOL
        elif operador in ('&&', '||'): #lógicas
            if tipo_esq == Tipo.BOOL and tipo_dir == Tipo.BOOL:
                return Tipo.BOOL

        print(f"[Erro - Linha: {linha}] - Tipos incompatíveis para o operador '{operador}'.")