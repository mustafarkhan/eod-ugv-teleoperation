"""Raspberry Pi GPIO drivers via gpiozero."""

from __future__ import annotations

import logging

from app.config import Settings

logger = logging.getLogger(__name__)


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


class GpioMotorDriver:
    """Dual H-bridge differential drive using gpiozero Motor + DigitalOutputDevice enable."""

    def __init__(self, settings: Settings) -> None:
        try:
            from gpiozero import DigitalOutputDevice, Motor
        except ImportError as exc:
            raise RuntimeError("gpiozero is required for DRIVER_MODE=gpio") from exc

        self._left = Motor(
            forward=settings.motor_left_forward,
            backward=settings.motor_left_backward,
            pwm=True,
        )
        self._right = Motor(
            forward=settings.motor_right_forward,
            backward=settings.motor_right_backward,
            pwm=True,
        )
        self._enable = DigitalOutputDevice(settings.motor_enable, initial_value=True)
        self._left_pct = 0.0
        self._right_pct = 0.0
        logger.info(
            "GPIO motors initialized LF=%d LB=%d RF=%d RB=%d EN=%d",
            settings.motor_left_forward,
            settings.motor_left_backward,
            settings.motor_right_forward,
            settings.motor_right_backward,
            settings.motor_enable,
        )

    def _apply(self, motor, pct: float) -> None:
        speed = _clamp(abs(pct) / 100.0, 0.0, 1.0)
        if speed < 0.01:
            motor.stop()
        elif pct >= 0:
            motor.forward(speed)
        else:
            motor.backward(speed)

    def set_pwm(self, left: float, right: float) -> None:
        self._left_pct = _clamp(left, -100, 100)
        self._right_pct = _clamp(right, -100, 100)
        self._apply(self._left, self._left_pct)
        self._apply(self._right, self._right_pct)

    def stop(self) -> None:
        self._left.stop()
        self._right.stop()
        self._left_pct = 0.0
        self._right_pct = 0.0

    def read_pwm(self) -> tuple[float, float]:
        return self._left_pct, self._right_pct

    def read_temps(self) -> tuple[float, float]:
        # Placeholder — wire DS18B20 or motor driver thermistors on real hardware
        return 35.0, 35.0

    def close(self) -> None:
        self.stop()
        self._enable.off()
        self._left.close()
        self._right.close()
        self._enable.close()


class GpioServoDriver:
    """PWM servo arm — gpiozero AngularServo or Servo."""

    def __init__(self, settings: Settings) -> None:
        try:
            from gpiozero import Servo
        except ImportError as exc:
            raise RuntimeError("gpiozero is required for DRIVER_MODE=gpio") from exc

        self._shoulder = Servo(settings.servo_shoulder)
        self._elbow = Servo(settings.servo_elbow)
        self._gripper = Servo(settings.servo_gripper)
        self._angles = (90.0, 45.0, 30.0)
        logger.info(
            "GPIO servos initialized shoulder=%d elbow=%d gripper=%d",
            settings.servo_shoulder,
            settings.servo_elbow,
            settings.servo_gripper,
        )

    def _angle_to_value(self, angle: float, min_a: float, max_a: float) -> float:
        mid = (min_a + max_a) / 2
        half = (max_a - min_a) / 2
        return _clamp((angle - mid) / half, -1.0, 1.0)

    def step(self, shoulder_rate: float, elbow_rate: float, gripper_rate: float, dt: float) -> None:
        s, e, g = self._angles
        s = _clamp(s + shoulder_rate * 60 * dt, 0, 180)
        e = _clamp(e + elbow_rate * 60 * dt, 0, 135)
        g = _clamp(g + gripper_rate * 40 * dt, 0, 90)
        self._angles = (s, e, g)
        self._shoulder.value = self._angle_to_value(s, 0, 180)
        self._elbow.value = self._angle_to_value(e, 0, 135)
        self._gripper.value = self._angle_to_value(g, 0, 90)

    def read_angles(self) -> tuple[float, float, float]:
        return self._angles

    def reset(self) -> None:
        self._angles = (90.0, 45.0, 30.0)
        self._shoulder.mid()
        self._elbow.mid()
        self._gripper.mid()

    def close(self) -> None:
        self.reset()
        self._shoulder.detach()
        self._elbow.detach()
        self._gripper.detach()
        self._shoulder.close()
        self._elbow.close()
        self._gripper.close()
