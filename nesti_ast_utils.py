from dataclasses import fields

from nesti_ast import No


def print_ast(no, nivel=0):
    indent = '    ' * nivel

    if isinstance(no, list):
        for item in no:
            print_ast(item, nivel)
        return

    if not isinstance(no, No):
        print(f'{indent}{no!r}')
        return

    print(f'{indent}{type(no).__name__} (linha={no.linha})')

    for campo in fields(no):
        if campo.name == 'linha':
            continue

        valor = getattr(no, campo.name)

        if isinstance(valor, (No, list)):
            print(f'{indent}    {campo.name}:')
            print_ast(valor, nivel + 2)
        else:
            print(f'{indent}    {campo.name}: {valor!r}')