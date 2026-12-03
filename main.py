import json
import random
from typing import Self

import pygame
import pygame_gui

pygame.init()

pygame.display.set_caption("Task Manager")
window_surface = pygame.display.set_mode((800, 600))

background = pygame.Surface((800, 600))
background.fill((40, 40, 40))

HILITE = "#FFFFFF"

font = pygame.font.SysFont(pygame.font.get_default_font(), 50, bold=True)

theme = json.load(open("theme.json"))
manager = pygame_gui.UIManager((800, 600), theme)

clock = pygame.time.Clock()

is_running = True
mx, my = 0, 0


class Task:
    instances = 0

    def __init__(self, text: str):
        self.selected = False
        self.element = pygame_gui.elements.UICheckBox(
            relative_rect=pygame.Rect((200, 200 + (Task.instances * 40)), (25, 25)),
            text=text,
            tool_tip_text="Toggle Done",
            initial_state=random.choice([True, False]),
            manager=manager,
        )
        self.delete_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect(
                (self.element.rect.left - 30, self.element.rect.y), (25, 25)
            ),
            text="x",
            manager=manager,
        )
        self.normal_colour = theme["check_box.label"]["colours"]["normal_text"]
        Task.instances += 1

    def remove(self):
        self.element.kill()
        self.delete_button.kill()
        Task.instances -= 1

    def serialize(self) -> dict:
        return {
                "element": {
                    "type": "checkbox",
                    "relative_rect": {
                        "x": self.element.relative_rect.x,
                        "y": self.element.relative_rect.y,
                        "w": self.element.relative_rect.w,
                        "h": self.element.relative_rect.h
                    },
                    "text": self.element.text,
                    "tool_tip_text": self.element.tool_tip_text,
                },
                "delete_button": {
                    "type": "button",
                    "relative_rect": {
                        "x": self.delete_button.relative_rect.x,
                        "y": self.delete_button.relative_rect.y,
                        "w": self.delete_button.relative_rect.w,
                        "h": self.delete_button.relative_rect.h
                    },
                    "text": self.delete_button.text,
                }
            }

    @staticmethod
    def deserialize():
        ...

    def rename(self, value: str):
        """
        Rename a task that is selected.
        """

        # safety buffer, not really used actually...
        if not self.selected:
            return

        self.element.set_text(value)
        self.set_selected(False)

    def set_selected(self, value: bool):
        """
        Select task and trigger highlight (#1)
        """

        self.selected = value
        label = self.element.text_label
        label.text_colour = HILITE if value else self.normal_colour
        label.rebuild()

    @staticmethod
    def is_valid(task: str, task_list: list[Self]) -> bool:
        """
        Determine if a task meets a set validation criteria.
        """

        for i in task_list:
            if i.element.text == task:
                return False

        if len(task) < 1:
            return False

        return True


sample_tasks = ["Walk the dog", "Mow the lawn", "Bring back the milk"]
tasks = [Task(random.choice(sample_tasks))]

new_task_textbox = pygame_gui.elements.UITextEntryLine(
    relative_rect=pygame.Rect((250, 500), (300, 45)),
    initial_text=random.choice(sample_tasks),
)

while is_running:
    time_delta = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            is_running = False

        if event.type == pygame.MOUSEMOTION:
            mx, my = pygame.mouse.get_pos()

        if event.type == pygame.MOUSEBUTTONDOWN:
            for task in tasks:
                if task.element.text_label.rect.collidepoint(event.pos):
                    new_state = not task.selected
                    for t in tasks:
                        t.set_selected(False)
                    task.set_selected(new_state)
                    break

        if event.type == pygame.KEYDOWN:
            text = new_task_textbox.get_text()
            if event.key == pygame.K_RETURN and Task.is_valid(text, tasks):
                selected = next((t for t in tasks if t.selected), None)
                if selected:
                    selected.rename(text)
                else:
                    tasks.append(Task(text))
                new_task_textbox.clear()

        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            for task in tasks[:]:
                _t = task
                if event.ui_element == task.delete_button:
                    task.remove()
                    tasks.remove(task)
                    # shuffle the tasks up
                    for _task in tasks:
                        if _t.element.rect.y < _task.element.rect.y:
                            x1, y1 = _task.element.get_abs_rect().topleft
                            x2, y2 = _task.delete_button.get_abs_rect().topleft
                            _task.element.set_position((x1, y1 - 40))
                            _task.delete_button.set_position((x2, y2 - 40))

        manager.process_events(event)

    manager.update(time_delta)

    window_surface.blit(background, (0, 0))
    manager.draw_ui(window_surface)

    pygame.display.update()
