from __future__ import annotations
from typing import TYPE_CHECKING
from dataclasses import dataclass

if TYPE_CHECKING:
    import n_ast as ast


@dataclass
class Simbolo:
    categoria: Categoria
    tipo: Tipo | None = None

    tipo_retorno: Tipo | None = None
    tem_retorno: bool = False
    qntd_var_locais: int | None = None
    params: list[Tipo] | None = None
    qntd_params: int | None = None  

    escopo: int | None = None
    deslocamento: int | None = None

    rotulo: str | None = None
    rotulo_saida: str | None = None



class Categoria:
    PROGRAM = 'program'
    VAR = 'var'
    PARAM = 'param'
    FUNC = 'func'

class Tipo:
    INT = 'int'
    BOOL = 'bool'
    VOID = 'void'

# Visitor base
class Visitador:
    def visita(self, no: ast.No):
        if no is None:
            return
        nome_metodo = f'visita_{type(no).__name__}'
        visitador = getattr(self, nome_metodo, self.visita_padrao)
        return visitador(no)

    def visita_padrao(self, no: ast.No):
        raise NotImplementedError(f"visita_{type(no).__name__} não foi implementada.")
