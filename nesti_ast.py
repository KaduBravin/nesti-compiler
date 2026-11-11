from __future__ import annotations
from dataclasses import dataclass, field
from typing import Literal
from semantico import Categoria, Tipo, Simbolo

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
    nome: Id
    variaveis: list[Decl_variavel]
    funcoes: list[Decl_funcao]
    comandos: list[Cmd]

@dataclass
class Decl_variavel(No):
    tipo: Literal['int', 'bool']
    nome: Id
    expr: Expr | None = None

@dataclass
class Decl_funcao(No):
    nome: Id
    tipo_retorno: Literal['int', 'bool', 'void']
    variaveis: list[Decl_variavel]
    funcoes: list[Decl_funcao]
    comandos: list[Cmd] 
    parametros: list[Parametro] | None = None

@dataclass
class Parametro(No):
    tipo: Literal['int', 'bool']
    nome: Id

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
    nome: Id
    argumentos: list[Expr] | None = None

@dataclass
class Atrib(Cmd):
    variavel: Id
    expressao: Expr

@dataclass
class Ret(Cmd):
    retorno: Expr | None

@dataclass
class Leitura(Cmd):
    ids: list[Id]

@dataclass
class Escrita(Cmd):
    ids: list[Expr]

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
