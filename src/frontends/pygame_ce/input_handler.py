"""Gamepad input manager translating controller events into keyboard/movement inputs."""

from __future__ import annotations

from typing import Any

import pygame
import pygame_gui


def is_ui_button_pressed(event: pygame.event.Event) -> bool:
    """Return True if event is a pygame_gui UI_BUTTON_PRESSED event."""
    return event.type == pygame_gui.UI_BUTTON_PRESSED


def is_ui_button_hovered(event: pygame.event.Event) -> bool:
    """Return True if event is a pygame_gui UI_BUTTON_ON_HOVERED event."""
    return event.type == pygame_gui.UI_BUTTON_ON_HOVERED


def get_mouse_wheel_delta(event: pygame.event.Event) -> int:
    """Return +1 for scroll up, -1 for scroll down, or 0 if not a MOUSEWHEEL event."""
    if event.type != pygame.MOUSEWHEEL:
        return 0
    if event.y > 0:
        return 1
    if event.y < 0:
        return -1
    return 0


class GamepadManager:
    """Translates pygame.joystick events and axes into standard game inputs."""

    AXIS_ACTIVATE: float = 0.55
    AXIS_RELEASE: float = 0.30
    MOVE_DEADZONE: float = 0.22

    _BUTTON_TO_KEY: dict[int, int] = {
        0: pygame.K_RETURN,  # A / Cross -> Confirm / Interact
        1: pygame.K_ESCAPE,  # B / Circle -> Cancel / Back
        2: pygame.K_SPACE,   # X / Square -> Interact / Skip
        3: pygame.K_t,       # Y / Triangle -> Fast Travel
        4: pygame.K_q,       # LB / L1 -> Previous Tab
        5: pygame.K_e,       # RB / R1 -> Next Tab
        6: pygame.K_TAB,     # Back / Select -> Toggle Minimap
        7: pygame.K_ESCAPE,  # Start / Options -> Menu
    }

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled
        self._joysticks: dict[int, Any] = {}
        self._axis_x_dir: int = 0
        self._axis_y_dir: int = 0
        if not self.enabled:
            return
        try:
            if not pygame.joystick.get_init():
                pygame.joystick.init()
            for idx in range(pygame.joystick.get_count()):
                joy = pygame.joystick.Joystick(idx)
                joy.init()
                iid = joy.get_instance_id()
                self._joysticks[iid] = joy
        except pygame.error:
            self._joysticks.clear()

    def handle_device_event(self, event: pygame.event.Event) -> bool:
        """Handle joystick hotplug events; return True if handled."""
        if not self.enabled:
            return False
        if event.type == pygame.JOYDEVICEADDED:
            try:
                joy = pygame.joystick.Joystick(event.device_index)
                joy.init()
                self._joysticks[joy.get_instance_id()] = joy
            except pygame.error:
                pass
            return True
        if event.type == pygame.JOYDEVICEREMOVED:
            self._joysticks.pop(getattr(event, "instance_id", -1), None)
            return True
        return False

    def translate_event(self, event: pygame.event.Event) -> list[pygame.event.Event]:
        """Translate a single pygame event into 0+ synthetic KEYDOWN events."""
        if not self.enabled:
            return []
        if self.handle_device_event(event):
            return []

        if event.type == pygame.JOYBUTTONDOWN:
            key = self._BUTTON_TO_KEY.get(getattr(event, "button", -1))
            if key is not None:
                return [pygame.event.Event(pygame.KEYDOWN, key=key)]
            return []

        if event.type == pygame.JOYHATMOTION:
            hx, hy = getattr(event, "value", (0, 0))
            out: list[pygame.event.Event] = []
            if hx < 0:
                out.append(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT))
            elif hx > 0:
                out.append(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
            if hy > 0:
                out.append(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP))
            elif hy < 0:
                out.append(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN))
            return out

        if event.type == pygame.JOYAXISMOTION:
            axis = getattr(event, "axis", -1)
            val = float(getattr(event, "value", 0.0))
            if axis == 0:
                if abs(val) < self.AXIS_RELEASE:
                    self._axis_x_dir = 0
                elif val <= -self.AXIS_ACTIVATE and self._axis_x_dir != -1:
                    self._axis_x_dir = -1
                    return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_LEFT)]
                elif val >= self.AXIS_ACTIVATE and self._axis_x_dir != 1:
                    self._axis_x_dir = 1
                    return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT)]
            elif axis == 1:
                if abs(val) < self.AXIS_RELEASE:
                    self._axis_y_dir = 0
                elif val <= -self.AXIS_ACTIVATE and self._axis_y_dir != -1:
                    self._axis_y_dir = -1
                    return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_UP)]
                elif val >= self.AXIS_ACTIVATE and self._axis_y_dir != 1:
                    self._axis_y_dir = 1
                    return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN)]
        return []

    def get_movement_vector(self) -> tuple[float, float, bool]:
        """Return (move_x, move_y, is_dashing) from the first active connected joystick."""
        if not self.enabled or not self._joysticks:
            return (0.0, 0.0, False)

        for joy in self._joysticks.values():
            try:
                mx = 0.0
                my = 0.0
                if joy.get_numaxes() >= 2:
                    ax = float(joy.get_axis(0))
                    ay = float(joy.get_axis(1))
                    if abs(ax) >= self.MOVE_DEADZONE:
                        mx = max(-1.0, min(1.0, ax))
                    if abs(ay) >= self.MOVE_DEADZONE:
                        my = max(-1.0, min(1.0, ay))
                if mx == 0.0 and my == 0.0 and joy.get_numhats() >= 1:
                    hx, hy = joy.get_hat(0)
                    mx = float(hx)
                    my = float(-hy)

                dashing = False
                num_btns = joy.get_numbuttons()
                if (num_btns > 1 and joy.get_button(1)) or (num_btns > 5 and joy.get_button(5)):
                    dashing = True
                if not dashing and joy.get_numaxes() > 5 and float(joy.get_axis(5)) > 0.3:
                    dashing = True

                if mx != 0.0 or my != 0.0 or dashing:
                    return (mx, my, dashing)
            except pygame.error:
                continue
        return (0.0, 0.0, False)
