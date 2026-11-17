"""CLI do ControleAereo: escolha entre AVL e Rubro-Negra."""

import argparse

from radar import SetorAereo


def mostrar_estatisticas(est):
    print(f"Comparações: {est.comparacoes} | Rotações: {est.rotacoes} | Recolorações: {est.recoloracoes}")
    for evento in est.eventos:
        print(f"  {evento}")


def mostrar_alertas(alertas):
    for alerta in alertas:
        print(f"ALERTA: {alerta.primeiro.codigo} e {alerta.segundo.codigo}: "
              f"separação vertical de {alerta.separacao} m (menor que 300 m).")


def mostrar_operacao(operacao):
    print(f"Voo {operacao.aviao.codigo}: {operacao.aviao.altitude} m")
    mostrar_estatisticas(operacao.estatisticas)
    mostrar_alertas(operacao.alertas)


def mostrar_lista(avioes):
    if not avioes:
        print("Nenhum avião encontrado.")
    for aviao in avioes:
        print(f"{aviao.codigo}: {aviao.altitude} m")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arvore", choices=("avl", "rn"), default="avl")
    parser.add_argument("--dados", default="voos.csv")
    args = parser.parse_args(argv)
    setor = SetorAereo(args.arvore)
    try:
        est = setor.carregar(args.dados)
    except FileNotFoundError:
        print("Arquivo não encontrado; iniciando setor vazio.")
    except (ValueError, OSError) as erro:
        print(f"Erro ao carregar: {erro}")
        return 1
    else:
        mostrar_estatisticas(est)
        mostrar_alertas(setor.alertas())
    print(f"Árvore: {args.arvore.upper()} | Aviões: {len(setor)}")
    try:
        while True:
            print("\n1 - Registrar avião\n2 - Mudar altitude\n3 - Retirar avião\n"
                  "4 - Listar aviões\n5 - Consultar faixa de altitude\n"
                  "6 - Desenhar árvore\n7 - Simular ciclos\n8 - Ver alertas\n0 - Salvar e sair")
            opcao = input("Opção: ").strip()
            try:
                if opcao == "0":
                    setor.salvar(args.dados)
                    print("Dados salvos.")
                    return 0
                if opcao == "1":
                    codigo = input("Código do voo: ")
                    altitude = int(input("Altitude (m): "))
                    mostrar_operacao(setor.registrar(codigo, altitude))
                elif opcao == "2":
                    codigo = input("Código do voo: ")
                    altitude = int(input("Nova altitude (m): "))
                    mostrar_operacao(setor.mudar_altitude(codigo, altitude))
                elif opcao == "3":
                    mostrar_operacao(setor.retirar(input("Código do voo: ")))
                    print("Avião retirado do setor.")
                elif opcao == "4":
                    mostrar_lista(setor.listar())
                elif opcao == "5":
                    minima = int(input("Altitude mínima (m): "))
                    maxima = int(input("Altitude máxima (m): "))
                    avioes, est = setor.faixa(minima, maxima)
                    mostrar_lista(avioes)
                    mostrar_estatisticas(est)
                elif opcao == "6":
                    if len(setor) > 64:
                        print("Desenho limitado a 64 aviões para manter a leitura.")
                    else:
                        print("Mais alto em cima, mais baixo embaixo; raiz à esquerda. V=vermelho, P=preto.")
                        print(setor.arvore.desenhar())
                        print(f"Altura: {setor.arvore.altura()}")
                elif opcao == "7":
                    ciclos = int(input("Quantidade de ciclos (1 a 100): "))
                    if not 1 <= ciclos <= 100:
                        raise ValueError("Informe de 1 a 100 ciclos.")
                    passo = int(input("Variação máxima por voo (m): "))
                    semente = int(input("Semente aleatória (ex.: 36): "))
                    for ciclo, operacoes in enumerate(setor.simular(ciclos, passo, semente), 1):
                        print(f"Ciclo {ciclo}")
                        for operacao in operacoes:
                            mostrar_operacao(operacao)
                elif opcao == "8":
                    alertas = setor.alertas()
                    mostrar_alertas(alertas)
                    if not alertas:
                        print("Sem alertas entre vizinhos.")
                else:
                    print("Opção inválida.")
            except (ValueError, KeyError, OSError) as erro:
                print(f"Erro: {erro}")
    except (EOFError, KeyboardInterrupt):
        print("\nEncerrado sem salvar as alterações desta sessão.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
