"""Simple Snake game using pygame."""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass
from typing import Iterable

import pygame


CELL_SIZE = 20
GRID_WIDTH = 30
GRID_HEIGHT = 20
WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE
FPS = 10

BACKGROUND_COLOR = (24, 24, 24)
SNAKE_COLOR = (0, 200, 80)
HEAD_COLOR = (0, 255, 120)
FOOD_COLOR = (220, 60, 60)
GRID_COLOR = (40, 40, 40)
TEXT_COLOR = (230, 230, 230)

DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_w: (0, -1),
    pygame.K_s: (0, 1),
    pygame.K_a: (-1, 0),
    pygame.K_d: (1, 0),
}


@dataclass
class Snake:
    body: list[tuple[int, int]]
    direction: tuple[int, int]

    def head(self) -> tuple[int, int]:
        return self.body[0]

    def move(self, grow: bool) -> None:
        dx, dy = self.direction
        x, y = self.head()
        new_head = ((x + dx) % GRID_WIDTH, (y + dy) % GRID_HEIGHT)
        self.body.insert(0, new_head)
        if not grow:
            self.body.pop()

    def collides_with_self(self) -> bool:
        return self.head() in self.body[1:]

    def change_direction(self, new_direction: tuple[int, int]) -> None:
        dx, dy = new_direction
        cur_dx, cur_dy = self.direction
        if (dx, dy) == (-cur_dx, -cur_dy):
            return
        self.direction = new_direction


@dataclass
class Food:
    position: tuple[int, int]


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Snake")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 24)
        self.reset()

    def reset(self) -> None:
        mid_x = GRID_WIDTH // 2
        mid_y = GRID_HEIGHT // 2
        self.snake = Snake(body=[(mid_x, mid_y)], direction=(1, 0))
        self.food = Food(position=self._random_empty_cell())
        self.score = 0
        self.game_over = False

    def _random_empty_cell(self) -> tuple[int, int]:
        occupied = set(self.snake.body)
        empty = [
            (x, y)
            for x in range(GRID_WIDTH)
            for y in range(GRID_HEIGHT)
            if (x, y) not in occupied
        ]
        return random.choice(empty)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.reset()
                if event.key in DIRECTIONS and not self.game_over:
                    self.snake.change_direction(DIRECTIONS[event.key])

    def update(self) -> None:
        if self.game_over:
            return
        next_head = (
            (self.snake.head()[0] + self.snake.direction[0]) % GRID_WIDTH,
            (self.snake.head()[1] + self.snake.direction[1]) % GRID_HEIGHT,
        )
        grow = next_head == self.food.position
        self.snake.move(grow=grow)
        if grow:
            self.score += 1
            self.food.position = self._random_empty_cell()
        if self.snake.collides_with_self():
            self.game_over = True

    def draw_grid(self) -> None:
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRID_COLOR, (0, y), (WINDOW_WIDTH, y))

    def draw_snake(self) -> None:
        for index, (x, y) in enumerate(self.snake.body):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            color = HEAD_COLOR if index == 0 else SNAKE_COLOR
            pygame.draw.rect(self.screen, color, rect)

    def draw_food(self) -> None:
        x, y = self.food.position
        rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(self.screen, FOOD_COLOR, rect)

    def draw_score(self) -> None:
        surface = self.font.render(f"Score: {self.score}", True, TEXT_COLOR)
        self.screen.blit(surface, (10, 10))

    def draw_game_over(self) -> None:
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        message = self.font.render("Game Over - Press R to Restart", True, TEXT_COLOR)
        rect = message.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        self.screen.blit(message, rect)

    def render(self) -> None:
        self.screen.fill(BACKGROUND_COLOR)
        self.draw_grid()
        self.draw_food()
        self.draw_snake()
        self.draw_score()
        if self.game_over:
            self.draw_game_over()
        pygame.display.flip()

    def run(self) -> None:
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
