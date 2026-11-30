from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal
from defs import Tipo, Simbolo
# Classes base

@dataclass
class No:
    linha: int = field(kw_only=True)

@dataclass
class Cmd(No):
    pass

@dataclass
class Expr(No):
    tipo: Tipo | None = field(default=None, init=False)

# Classes 
@dataclass 
class Programa(No):
    id: Id
    variaveis: list[Decl_variavel]
    funcoes: list[Decl_funcao]
    comandos: list[Cmd]

@dataclass
class Decl_variavel(No):
    tipo: Literal['int', 'bool']
    id: Id
    expr: Expr | None = None

@dataclass
class Decl_funcao(No):
    id: Id
    tipo_retorno: Literal['int', 'bool', 'void']
    variaveis: list[Decl_variavel]
    funcoes: list[Decl_funcao]
    comandos: list[Cmd] 
    parametros: list[Parametro] = field(default_factory=list)

@dataclass
class Parametro(No):
    id: Id
    tipo: Literal['int', 'bool']

@dataclass
class OpBin(Expr):
    operador: Literal['+', '-', '*', '/', 
                      '==', '!=', '<', '>', 
                      '>=', '<=', '&&', '||']
    esquerdo: Expr
    direito: Expr

@dataclass
class OpUnaria(Expr):
    operador: Literal['-', '!']
    direito: Expr

@dataclass
class Id(Expr):
    nome: str
    simbolo: Simbolo | None = field(default=None, init=False)

@dataclass
class Num(Expr):
    valor: int

@dataclass
class Bool(Expr):
    valor: Literal['true', 'false']

@dataclass
class Chamada(Expr):
    id: Id
    argumentos: list[Expr] = field(default_factory=list)

@dataclass
class Atrib(Cmd):
    id: Id
    expressao: Expr

@dataclass
class Ret(Cmd):
    retorno: Expr | None

@dataclass
class Leitura(Cmd):
    ids: list[Id]

@dataclass
class Escrita(Cmd):
    exprs: list[Expr]

@dataclass
class Condicional(Cmd):
    condicao: Expr
    bloco_if: list[Cmd]
    bloco_else: list[Cmd] | None = None

@dataclass
class Repeticao(Cmd):
    condicao: Expr
    bloco: list[Cmd]

@dataclass
class Chamada_Cmd(Cmd):
    chamada: Chamada
