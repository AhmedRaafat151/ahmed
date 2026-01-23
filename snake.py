"""Polished Snake game using pygame.

Controls:
- Arrow keys / WASD: move
- P: pause/resume
- R: restart after game over
- Esc: quit
"""
from __future__ import annotations

import random
import sys
from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class GameConfig:
    cell_size: int = 20
    grid_width: int = 32
    grid_height: int = 24
    fps: int = 12
    speed_up_every: int = 5
    max_fps: int = 20

    @property
    def window_width(self) -> int:
        return self.grid_width * self.cell_size

    @property
    def window_height(self) -> int:
        return self.grid_height * self.cell_size


@dataclass
class Snake:
    body: list[tuple[int, int]]
    direction: tuple[int, int]

    def head(self) -> tuple[int, int]:
        return self.body[0]

    def change_direction(self, new_direction: tuple[int, int]) -> None:
        dx, dy = new_direction
        cur_dx, cur_dy = self.direction
        if (dx, dy) == (-cur_dx, -cur_dy):
            return
        self.direction = new_direction

    def move(self, grow: bool) -> None:
        dx, dy = self.direction
        x, y = self.head()
        new_head = (x + dx, y + dy)
        self.body.insert(0, new_head)
        if not grow:
            self.body.pop()

    def collides_with_self(self) -> bool:
        return self.head() in self.body[1:]


@dataclass
class Food:
    position: tuple[int, int]


class Game:
    BACKGROUND_COLOR = (18, 18, 20)
    GRID_COLOR = (36, 36, 40)
    SNAKE_COLOR = (0, 200, 90)
    HEAD_COLOR = (0, 255, 120)
    FOOD_COLOR = (230, 70, 70)
    TEXT_COLOR = (235, 235, 235)
    MUTED_TEXT_COLOR = (160, 160, 160)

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

    def __init__(self, config: GameConfig) -> None:
        pygame.init()
        pygame.display.set_caption("Snake")
        self.config = config
        self.screen = pygame.display.set_mode(
            (config.window_width, config.window_height)
        )
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("arial", 22)
        self.large_font = pygame.font.SysFont("arial", 36)
        self.reset()

    def reset(self) -> None:
        mid_x = self.config.grid_width // 2
        mid_y = self.config.grid_height // 2
        self.snake = Snake(body=[(mid_x, mid_y)], direction=(1, 0))
        self.food = Food(position=self._random_empty_cell())
        self.score = 0
        self.best_score = getattr(self, "best_score", 0)
        self.game_over = False
        self.paused = False
        self.current_fps = self.config.fps

    def _random_empty_cell(self) -> tuple[int, int]:
        occupied = set(self.snake.body)
        empty = [
            (x, y)
            for x in range(self.config.grid_width)
            for y in range(self.config.grid_height)
            if (x, y) not in occupied
        ]
        return random.choice(empty)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_p and not self.game_over:
                    self.paused = not self.paused
                if event.key == pygame.K_r and self.game_over:
                    self.reset()
                if event.key in self.DIRECTIONS and not self.game_over:
                    self.snake.change_direction(self.DIRECTIONS[event.key])

    def update(self) -> None:
        if self.game_over or self.paused:
            return

        dx, dy = self.snake.direction
        next_head = (self.snake.head()[0] + dx, self.snake.head()[1] + dy)

        grow = next_head == self.food.position
        self.snake.move(grow=grow)

        if self._hits_wall(self.snake.head()):
            self.game_over = True
            return

        if self.snake.collides_with_self():
            self.game_over = True
            return

        if grow:
            self.score += 1
            self.best_score = max(self.best_score, self.score)
            self.food.position = self._random_empty_cell()
            self._maybe_speed_up()

    def _hits_wall(self, head: tuple[int, int]) -> bool:
        x, y = head
        return (
            x < 0
            or y < 0
            or x >= self.config.grid_width
            or y >= self.config.grid_height
        )

    def _maybe_speed_up(self) -> None:
        if self.score % self.config.speed_up_every != 0:
            return
        self.current_fps = min(self.current_fps + 1, self.config.max_fps)

    def draw_grid(self) -> None:
        for x in range(0, self.config.window_width, self.config.cell_size):
            pygame.draw.line(
                self.screen,
                self.GRID_COLOR,
                (x, 0),
                (x, self.config.window_height),
            )
        for y in range(0, self.config.window_height, self.config.cell_size):
            pygame.draw.line(
                self.screen,
                self.GRID_COLOR,
                (0, y),
                (self.config.window_width, y),
            )

    def draw_snake(self) -> None:
        for index, (x, y) in enumerate(self.snake.body):
            rect = pygame.Rect(
                x * self.config.cell_size,
                y * self.config.cell_size,
                self.config.cell_size,
                self.config.cell_size,
            )
            color = self.HEAD_COLOR if index == 0 else self.SNAKE_COLOR
            pygame.draw.rect(self.screen, color, rect)

    def draw_food(self) -> None:
        x, y = self.food.position
        rect = pygame.Rect(
            x * self.config.cell_size,
            y * self.config.cell_size,
            self.config.cell_size,
            self.config.cell_size,
        )
        pygame.draw.rect(self.screen, self.FOOD_COLOR, rect)

    def draw_hud(self) -> None:
        score_surface = self.font.render(
            f"Score: {self.score}", True, self.TEXT_COLOR
        )
        best_surface = self.font.render(
            f"Best: {self.best_score}", True, self.MUTED_TEXT_COLOR
        )
        self.screen.blit(score_surface, (12, 10))
        self.screen.blit(best_surface, (12, 34))

    def draw_overlay(self, title: str, subtitle: str) -> None:
        overlay = pygame.Surface(
            (self.config.window_width, self.config.window_height)
        )
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        title_surface = self.large_font.render(title, True, self.TEXT_COLOR)
        subtitle_surface = self.font.render(subtitle, True, self.MUTED_TEXT_COLOR)

        title_rect = title_surface.get_rect(
            center=(self.config.window_width // 2, self.config.window_height // 2 - 20)
        )
        subtitle_rect = subtitle_surface.get_rect(
            center=(self.config.window_width // 2, self.config.window_height // 2 + 18)
        )
        self.screen.blit(title_surface, title_rect)
        self.screen.blit(subtitle_surface, subtitle_rect)

    def render(self) -> None:
        self.screen.fill(self.BACKGROUND_COLOR)
        self.draw_grid()
        self.draw_food()
        self.draw_snake()
        self.draw_hud()

        if self.paused:
            self.draw_overlay("Paused", "Press P to resume")
        if self.game_over:
            self.draw_overlay("Game Over", "Press R to restart")

        pygame.display.flip()

    def run(self) -> None:
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(self.current_fps)


def main() -> None:
    config = GameConfig()
    Game(config).run()


if __name__ == "__main__":
    main()
