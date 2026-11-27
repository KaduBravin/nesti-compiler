from __future__ import annotations
import n_ast as ast
from defs import Visitador, Simbolo, Categoria, Tipo


class GeradorCodigo(Visitador):
    MEPA_BIN = {
        '+' : 'SOMA',
        '-' : 'SUBT',
        '*' : 'MULT',
        '/' : 'DIVI',
        '||': 'DISJ',
        '&&': 'CONJ',
        '==': 'CMIG',
        '!=': 'CMDG',
        '<' : 'CMME',
        '>' : 'CMMA',
        '>=': 'CMAG',
        '<=': 'CMEG'
        }

    # Separar SUBT de INVR
    MEPA_UNARIA = {
        '!' : 'NEGA',
        '-' : 'INVR'
        }

    def __init__(self):
        self.instrucoes = []
        self.qntd_rotulos = 0
        self.nivel_atual = 0 
        self.funcao_atual = None


    def _novo_rotulo(self):
        num_rotulo = self.qntd_rotulos
        self.qntd_rotulos += 1
        return f"R{num_rotulo:02d}"

    def _gerar(self, instrucao: str):
        self.instrucoes.append(f"   {instrucao}")


    def _gerar_rotulo(self, rotulo: str):
        self.instrucoes.append(f"{rotulo}: NADA")

    def visita_Programa(self, no: ast.Programa):
        s_simbolo = no.id.simbolo
        self._gerar("INPP")

        n_locais = s_simbolo.qntd_var_locais 
        if n_locais > 0:
            self._gerar(f"AMEM {n_locais}")


        self._visita_bloco(no)

        if n_locais > 0:
            self._gerar(f"DMEM {n_locais}")

        self._gerar("PARA")
        self._gerar("FIM")


    # método para visitar variáveis, funções e comandos respectivamente
    def _visita_bloco(self, no: ast.Programa | ast.Decl_funcao):

        for decl_var in no.variaveis:
            self.visita(decl_var)

        if no.funcoes:
            rotulo_inicio = self._novo_rotulo()

            self._gerar(f"DSVS {rotulo_inicio}")

            for decl_func in no.funcoes:
                self.visita(decl_func)

            self._gerar_rotulo(rotulo_inicio)
            
        for cmd in no.comandos:
            self.visita(cmd)


    def visita_Decl_variavel(self, no: ast.Decl_variavel):
        if no.expr is not None:
            self.visita(no.expr)
            s_simbolo = no.id.simbolo
            self._gerar(f"ARMZ {s_simbolo.escopo},{s_simbolo.deslocamento}")


    def visita_Decl_funcao(self, no: ast.Decl_funcao):
        s_simbolo = no.id.simbolo

        nivel_anterior = self.nivel_atual
        funcao_anterior = self.funcao_atual

        self.nivel_atual = s_simbolo.escopo + 1
        self.funcao_atual = s_simbolo

        rotulo_funcao = self._novo_rotulo()
        s_simbolo.rotulo = rotulo_funcao

        self._gerar_rotulo(rotulo_funcao)
        self._gerar(f"ENPR {self.nivel_atual}")

        n_locais = s_simbolo.qntd_var_locais 

        if n_locais > 0:
            self._gerar(f"AMEM {n_locais}")

        rotulo_saida = self._novo_rotulo()
        s_simbolo.rotulo_saida = rotulo_saida 

        self._visita_bloco(no)

        self._gerar_rotulo(rotulo_saida)

        if n_locais > 0:
            self._gerar(f"DMEM {n_locais}")

        # Retorna da funcao
        qntd_param = s_simbolo.qntd_params

        self._gerar(f"RTPR {qntd_param}")

        #Restaura o contexto
        self.nivel_atual = nivel_anterior
        self.funcao_atual = funcao_anterior
       
    
    def visita_Parametro(self, no: ast.Parametro):
        pass
        
    
    def visita_Atrib(self, no: ast.Atrib):
        s_simbolo = no.id.simbolo
        self.visita(no.expressao)
        self._gerar(f"ARMZ {s_simbolo.escopo},{s_simbolo.deslocamento}")
    

    def visita_OpUnaria(self, no: ast.OpUnaria):
        self.visita(no.direito)
        self._gerar(self.MEPA_UNARIA[no.operador])
        

    def visita_OpBin(self, no: ast.OpBin):
        self.visita(no.esquerdo)
        self.visita(no.direito)

        self._gerar(self.MEPA_BIN[no.operador])

    def visita_Num(self, no: ast.Num):
        self._gerar(f"CRCT {no.valor}")


    def visita_Bool(self, no: ast.Bool):
        if no.valor == 'true':
            valor = 1
        else:
            valor = 0
        self._gerar(f"CRCT {valor}")
        
    
    def visita_Id(self, no: ast.Id):
        s_simbolo = no.simbolo
        self._gerar(f"CRVL {s_simbolo.escopo},{s_simbolo.deslocamento}")

    def visita_Escrita(self, no: ast.Escrita):
        for expr in no.exprs:
            self.visita(expr)
            self._gerar("IMPR")


    def visita_Leitura(self, no: ast.Leitura):
        for id in no.ids:
            self._gerar("LEIT")
            self._gerar(f"ARMZ {id.simbolo.escopo},{id.simbolo.deslocamento}")


    def visita_Repeticao(self, no: ast.Repeticao):
        rotulo_inicio = self._novo_rotulo()
        self._gerar_rotulo(rotulo_inicio)
        rotulo_fim = self._novo_rotulo()

        self.visita(no.condicao)
        self._gerar(f"DSVF {rotulo_fim}")

        for cmd in no.bloco:
            self.visita(cmd)

        self._gerar(f"DSVS {rotulo_inicio}")
        self._gerar_rotulo(rotulo_fim)


    def visita_Condicional(self, no: ast.Condicional):
        self.visita(no.condicao)

        rotulo_fim = self._novo_rotulo()

        if no.bloco_else is None: 
        
            self._gerar(f"DSVF {rotulo_fim}")

            for cmd in no.bloco_if:
                self.visita(cmd)


        else: 
            rotulo_else = self._novo_rotulo()

            self._gerar(f"DSVF {rotulo_else}")

            for cmd in no.bloco_if:
                self.visita(cmd)

            self._gerar(f"DSVS {rotulo_fim}")

            self._gerar_rotulo(rotulo_else)
            
            for cmd in no.bloco_else:
                self.visita(cmd)

        self._gerar_rotulo(rotulo_fim)

          
            
    def visita_Chamada_Cmd(self, no: ast.Chamada_Cmd):
        self.visita(no.chamada)

        if no.chamada.id.simbolo.tipo_retorno != Tipo.VOID:
            self._gerar("DMEM 1")


    def visita_Chamada(self, no: ast.Chamada):
        s_simbolo = no.id.simbolo

        if s_simbolo.tipo_retorno != Tipo.VOID: 
            self._gerar(f"AMEM 1")

        if no.argumentos:
            for args in reversed(no.argumentos):
                self.visita(args)

        self._gerar(f"CHPR {s_simbolo.rotulo},{self.nivel_atual}")


    def visita_Ret(self, no: ast.Ret):
       if no.retorno is not None:
           self.visita(no.retorno)
           deslocamento = - (5 + self.funcao_atual.qntd_params)

           self._gerar(f"ARMZ {self.nivel_atual},{deslocamento}")

       self._gerar(f"DSVS {self.funcao_atual.rotulo_saida}")
        



        
