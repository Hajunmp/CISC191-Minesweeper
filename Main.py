import tkinter as tk
from Model.Game import Game
from Model.Enums import Difficulty
from MinesweeperWindow import MinesweeperWindow
from GameController import GameController


def main():
    root = tk.Tk()
    game = Game(Difficulty.BEGINNER)
    window = MinesweeperWindow(root, game)   # View
    GameController(game, window)             # Controller
    root.mainloop()


if __name__ == "__main__":
    main()