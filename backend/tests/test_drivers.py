import asyncio

import pytest

from app.config import Settings
from app.drivers.mock import MockMotorDriver, MockServoDriver
from app.hardware.kinematics import KinematicsEngine
from app.hardware.pi_backend import PiHardwareBackend
from app.models.messages import DriveCommand


def test_mock_motor_driver_pwm():
    motor = MockMotorDriver()
    motor.set_pwm(60, 40)
    left, right = motor.read_pwm()
    assert left == 60
    assert right == 40
    motor.stop()
    assert motor.read_pwm() == (0.0, 0.0)


def test_mock_servo_driver_step():
    servo = MockServoDriver()
    servo.step(1.0, 0.0, 0.0, 0.5)
    shoulder, _, _ = servo.read_angles()
    assert shoulder > 90.0


def test_kinematics_forward():
    kin = KinematicsEngine()
    left, right, lin, _, _, _, _ = kin.step(DriveCommand(linear=1.0, seq=1))
    assert lin > 0
    assert left > 0 or right > 0


@pytest.mark.asyncio
async def test_pi_backend_drive():
    settings = Settings(robot_backend="pi", driver_mode="mock")
    robot = PiHardwareBackend(settings=settings)
    for _ in range(30):
        robot.apply_command(DriveCommand(linear=0.8, angular=0.2, seq=1))
        await asyncio.sleep(0.02)
    telem = robot.get_telemetry()
    assert telem.speed.linear > 0.05
    assert telem.motors.left > 0 or telem.motors.right > 0


def test_pi_backend_estop():
    settings = Settings(robot_backend="pi", driver_mode="mock")
    robot = PiHardwareBackend(settings=settings)
    robot.apply_command(DriveCommand(linear=1.0, seq=1))
    robot.apply_command(DriveCommand(estop=True, seq=2))
    telem = robot.get_telemetry()
    assert telem.estop_active
    assert telem.speed.linear == 0.0
