from dataclasses import dataclass

@dataclass
class Simbolo:
    nome: str
    categoria: Categoria
    deslocamento: int | None = None
    tipo: Tipo | None = None
    tipo_retorno: Tipo | None = None
    params: list[str] | None = None

class Categoria:
    PROGRAM = 'PROGRAM'
    VAR = 'VAR'
    PARAM = 'PARAM'
    FUNC = 'FUNC'

class Tipo:
    INT = 'INT'
    BOOL = 'BOOL'
    VOID = 'VOID'

class TabSimbolos:
    def __init__(self):
        self.escopos = [{}]
        self.nivel = 0   

    # coloca um símbolo na tabela
    def instalar(self, simbolo: Simbolo):
        self.escopos[-1][simbolo.nome] = simbolo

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

    def visita_Programa(self, no):
        s_programa = Simbolo(no.nome.nome, Categoria.PROGRAM, 0)
        no.nome.simbolo = s_programa
        self.tab_simbolos.instalar(s_programa)
        self._visita_bloco(no)

    def _visita_bloco(self, no):
        for decl_var in no.variaveis:
            self.visita(decl_var)

        for decl_func in no.funcoes:
            self.visita(decl_func)
            
        for cmd in no.comandos:
            self.visita(cmd)

    
            
        
        
    

x = TabSimbolos()
simbolo = Simbolo('Carlos', Categoria.VAR, 0)
simbolo2 = Simbolo('Ana Maria', Categoria.VAR, 0)
x.instalar(simbolo)
x.abre_escopo()
x.instalar(simbolo2)
print(x)

print(x.buscar('Carlos'))  # Deve encontrar o símbolo de Carlos