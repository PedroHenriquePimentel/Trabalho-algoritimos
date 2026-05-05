import curses
import random
import time
import os

ARQUIVO = "ranking.txt"

# ---------- GARANTE ARQUIVO ----------
def garantir_arquivo():
    if not os.path.exists(ARQUIVO):
        with open(ARQUIVO, "w", encoding="utf-8"):
            pass

# ---------- SALVAR (CORRIGIDO FINAL) ----------
def salvar(nome, pontos):
    garantir_arquivo()

    with open(ARQUIVO, "a+", encoding="utf-8") as f:
        f.seek(0, os.SEEK_END)

        # garante quebra de linha correta
        if f.tell() > 0:
            f.seek(f.tell() - 1)
            if f.read(1) != "\n":
                f.write("\n")

        f.write(f"{nome}:{pontos}\n")

# ---------- LER RANKING ----------
def ler_ranking():
    garantir_arquivo()
    ranking = []

    with open(ARQUIVO, "r", encoding="utf-8") as f:
        for linha in f:
            linha = linha.strip()

            if ":" not in linha:
                continue

            partes = linha.split(":")
            if len(partes) != 2:
                continue

            nome, pontos = partes

            try:
                ranking.append((nome, int(pontos)))
            except:
                continue

    return sorted(ranking, key=lambda x: x[1], reverse=True)

# ---------- TELA RANKING ----------
def tela_ranking(stdscr):
    stdscr.clear()
    h, w = stdscr.getmaxyx()

    stdscr.addstr(0, 0, "=== RANKING ===")

    ranking = ler_ranking()

    if not ranking:
        stdscr.addstr(2, 0, "Nenhum jogador ainda!")
    else:
        for i, (nome, pontos) in enumerate(ranking[:10], start=1):
            if i >= h - 2:
                break
            stdscr.addstr(i, 0, f"{i}. {nome} - {pontos}"[:w-1])

    stdscr.addstr(h-2, 0, "Pressione qualquer tecla...")
    stdscr.refresh()

    # limpa buffer
    stdscr.nodelay(True)
    while stdscr.getch() != -1:
        pass

    stdscr.nodelay(False)
    stdscr.getch()
    stdscr.nodelay(True)

# ---------- JOGO ----------
def jogo(stdscr, nome):
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(100)

    altura, largura = 10, 20

    cobra = [(5, 5), (5, 4), (5, 3)]
    direcao = curses.KEY_RIGHT

    comida = (random.randint(1, altura-2), random.randint(1, largura-2))
    pontos = 0

    while True:
        stdscr.clear()
        h, w = stdscr.getmaxyx()

        if h < altura or w < largura:
            stdscr.addstr(0, 0, "Aumente o terminal!")
            stdscr.refresh()
            time.sleep(1)
            continue

        # borda
        for i in range(largura):
            stdscr.addstr(0, i, "#")
            stdscr.addstr(altura-1, i, "#")
        for i in range(altura):
            stdscr.addstr(i, 0, "#")
            stdscr.addstr(i, largura-1, "#")

        # comida
        stdscr.addstr(comida[0], comida[1], "*")

        # cobra
        for y, x in cobra:
            stdscr.addstr(y, x, "O")

        stdscr.addstr(altura, 0, f"{nome} | Pontos: {pontos}"[:w-1])

        tecla = stdscr.getch()

        if tecla == curses.KEY_UP:
            direcao = curses.KEY_UP
        elif tecla == curses.KEY_DOWN:
            direcao = curses.KEY_DOWN
        elif tecla == curses.KEY_LEFT:
            direcao = curses.KEY_LEFT
        elif tecla == curses.KEY_RIGHT:
            direcao = curses.KEY_RIGHT

        y, x = cobra[0]

        if direcao == curses.KEY_UP:
            y -= 1
        elif direcao == curses.KEY_DOWN:
            y += 1
        elif direcao == curses.KEY_LEFT:
            x -= 1
        elif direcao == curses.KEY_RIGHT:
            x += 1

        nova = (y, x)

        # colisões
        if y == 0 or y == altura-1 or x == 0 or x == largura-1 or nova in cobra:
            break

        cobra.insert(0, nova)

        if nova == comida:
            pontos += 10
            comida = (random.randint(1, altura-2), random.randint(1, largura-2))
        else:
            cobra.pop()

        time.sleep(0.1)

    salvar(nome, pontos)

    stdscr.clear()
    stdscr.addstr(5, 5, f"GAME OVER! Pontos: {pontos}")
    stdscr.refresh()
    time.sleep(2)

# ---------- MENU ----------
def menu(stdscr, nome):
    curses.curs_set(0)
    stdscr.nodelay(True)

    while True:
        stdscr.clear()
        stdscr.addstr(2, 2, "=== COBRINHA ===")
        stdscr.addstr(3, 2, f"Jogador: {nome}")
        stdscr.addstr(5, 2, "1 - Jogar")
        stdscr.addstr(6, 2, "2 - Ranking")
        stdscr.addstr(7, 2, "3 - Sair")

        stdscr.refresh()

        stdscr.nodelay(False)
        tecla = stdscr.getch()
        stdscr.nodelay(True)

        if tecla == ord('1'):
            jogo(stdscr, nome)

        elif tecla == ord('2'):
            tela_ranking(stdscr)

        elif tecla == ord('3'):
            break

# ---------- INÍCIO ----------
garantir_arquivo()

nome = input("Digite seu nome: ")

curses.wrapper(lambda stdscr: menu(stdscr, nome))