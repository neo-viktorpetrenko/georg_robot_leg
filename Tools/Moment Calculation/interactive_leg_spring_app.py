"""
Interactive leg and spring simulation (PySide6).

Install:
    pip install PySide6 matplotlib numpy vector

Run:
    python interactive_leg_spring_app.py

All geometry, spring-force, moment, and plotting calculations are delegated
to spring_moment_graphs.py. This file contains the PySide6 UI only.
"""

import sys
import numpy as np

import spring_moment_graphs as smg

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


BASE_LEG_PARAMETERS = {
    "s1": 410,
    "s2": 410,
    "sT": 800,
    "FS1": 58.86,
    "FM2": 10,
    "FS2": 19.62,
    "FM3": 10,
    "FT": 15 * 9.81,
    "l1_1": 60,
    "l1_2": 390,
    "l2_1": 80,
    "l2_2": 400,
    "y0_1": 85,
    "y0_2": 85,
    "y0_3": 85,
}

BASE_SPRING_PARAMETERS = {
    "spring1": {"l0": 486, "maximalhub": 160, "max_federkraft": 300},
    "spring2": {"l0": 526, "maximalhub": 220, "max_federkraft": 250},
}

# The angle is stored in radians because the file spring_moment_graphs expects radians.
leg_display_angle = np.deg2rad(10)


class ParameterControl(QWidget):
    """A label plus a numeric spinbox."""
    def __init__(self, label, value, minimum, maximum, step=1, decimals=1, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel(label)
        self.spin = QDoubleSpinBox()
        self.spin.setRange(-10000, 10000)
        self.spin.setSingleStep(step)
        self.spin.setDecimals(decimals)
        self.spin.setValue(value)
        self.spin.setKeyboardTracking(False)
        self.spin.setMinimumWidth(105)
        layout.addWidget(self.label, 1)
        layout.addWidget(self.spin)

    def value(self):
        return self.spin.value()


class SimulationWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Interactive Leg & Spring Simulation")
        self.resize(1450, 950)
        self.controls = {}
        self.spring_controls = {"spring1": {}, "spring2": {}}

        root = QWidget()
        main_layout = QHBoxLayout(root)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumWidth(350)
        scroll.setMaximumWidth(450)
        parameter_panel = QWidget()
        parameter_layout = QVBoxLayout(parameter_panel)

        geom_box = QGroupBox("Spring mounting geometry")
        geom_form = QFormLayout(geom_box)
        geometry_specs = [
            ("l1_1", "l1_1 (mm)", 30, 0, 200, 1),
            ("l1_2", "l1_2 (mm)", 380, 0, 500, 1),
            ("l2_1", "l2_1 (mm)", 80, 0, 200, 1),
            ("l2_2", "l2_2 (mm)", 390, 0, 500, 1),
        ]
        for key, label, value, low, high, step in geometry_specs:
            control = ParameterControl(label, value, low, high, step)
            self.controls[key] = control
            geom_form.addRow(control)
        parameter_layout.addWidget(geom_box)

        spring_specs = [
            ("l0", "Free length l0 (mm)", 146, 20, 600, 1),
            ("maximalhub", "Max travel (mm)", 40, 1, 300, 1),
            ("max_federkraft", "Max force (N)", 100, 0, 1000, 5),
        ]
        for spring_key, title in (
            ("spring1", "Foot spring (spring1)"),
            ("spring2", "Knee spring (spring2)"),
        ):
            box = QGroupBox(title)
            form = QFormLayout(box)
            for key, label, default, low, high, step in spring_specs:
                value = BASE_SPRING_PARAMETERS[spring_key][key]
                control = ParameterControl(label, value, low, high, step)
                self.spring_controls[spring_key][key] = control
                form.addRow(control)
            parameter_layout.addWidget(box)

        settings_box = QGroupBox("Plot settings")
        settings_form = QFormLayout(settings_box)
        self.motor_limit = ParameterControl(
            "Motor torque limit (Nm)", 14, 1, 50, 0.5, decimals=1
        )
        settings_form.addRow(self.motor_limit)

        # Integer slider maps 0..90 degrees to 0..90 degrees.
        angle_row = QWidget()
        angle_layout = QVBoxLayout(angle_row)
        angle_layout.setContentsMargins(0, 0, 0, 0)
        self.angle_label = QLabel("Leg display angle: 10°")
        self.angle_slider = QSlider(Qt.Orientation.Horizontal)
        self.angle_slider.setRange(0, 90)
        self.angle_slider.setSingleStep(1)
        self.angle_slider.setPageStep(5)
        self.angle_slider.setValue(int(round(np.rad2deg(leg_display_angle))))
        angle_layout.addWidget(self.angle_label)
        angle_layout.addWidget(self.angle_slider)
        settings_form.addRow(angle_row)

        parameter_layout.addWidget(settings_box)
        parameter_layout.addStretch(1)
        scroll.setWidget(parameter_panel)
        main_layout.addWidget(scroll)

        self.figure = Figure(figsize=(12, 9), constrained_layout=False)
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, 1)
        self.setCentralWidget(root)

        for control in self.controls.values():
            control.spin.valueChanged.connect(self.update_plots)
        for group in self.spring_controls.values():
            for control in group.values():
                control.spin.valueChanged.connect(self.update_plots)
        self.motor_limit.spin.valueChanged.connect(self.update_plots)
        self.angle_slider.valueChanged.connect(self.on_angle_changed)

        self.update_plots()

    def current_parameters(self):
        leg_parameters = BASE_LEG_PARAMETERS.copy()
        leg_parameters.update({
            key: control.value() for key, control in self.controls.items()
        })
        spring_parameters = {
            name: {key: control.value() for key, control in controls.items()}
            for name, controls in self.spring_controls.items()
        }
        return leg_parameters, spring_parameters

    def on_angle_changed(self, degrees):
        global leg_display_angle
        leg_display_angle = np.deg2rad(degrees)
        self.angle_label.setText(f"Leg display angle: {degrees}°")
        self.update_plots()

    def update_plots(self, *_):
        leg_parameters, spring_parameters = self.current_parameters()
        smg.create_simulation_figure(
            leg_parameters=leg_parameters,
            spring_parameters=spring_parameters,
            max_motor_moment=self.motor_limit.value(),
            leg_display_angle=leg_display_angle,
            figure=self.figure,
        )
        self.canvas.draw_idle()


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = SimulationWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
