import pygame
import sys
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE
from database import init_database
from game import Game


def main():
    # 初始化数据库
    init_database()

    # 初始化Pygame
    pygame.init()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

    # 启动游戏
    game = Game(screen)
    game.run()


if __name__ == "__main__":
    main()
