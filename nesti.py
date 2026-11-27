import sys
from lexer import NestiLexer
from parser import NestiParser
from semantico import VisitadorSemantico
from gerador_codigo import GeradorCodigo

def main() -> int:
    fonte = sys.stdin.read()
    lexer = NestiLexer()
    parser = NestiParser()
    raiz_ast = parser.parse(fonte, lexer)

    if lexer.tem_erro or parser.tem_erro or raiz_ast is None:
        print("Análise interrompida: foram encontrados erros léxicos ou sintáticos.")
        return 1

    print("Análise léxica e sintática concluída com sucesso.")

    semantico = VisitadorSemantico()
    if not semantico.analisar(raiz_ast):
        for erro in semantico.erros:
            print(erro)
        print(f"Análise semântica concluída com {len(semantico.erros)} erro(s).")
        return 1

    print("Análise semântica concluída com sucesso.")
    print("Programa NESTI válido.")
    gerador = GeradorCodigo()
    gerador.visita(raiz_ast)
    with open('saida.mepa', 'w') as arquivo_saida:
        arquivo_saida.write('\n'.join(gerador.instrucoes))
    return 0



if __name__ == "__main__":
    sys.exit(main())
