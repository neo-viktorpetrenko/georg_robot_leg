# Moment Calculation

These python scripts were written to assist in choosing springs for a 3 axis robot leg, that would compensate most of the moment acting on the joints.

## Use
Install the following python packages:
- numpy
- PySide6
- vector
Download the two python scripts and run `pyton <filename>`where you saved them.

If you open the file spring_moment_graphs, you'll get the graphs as a matplotlib window.
If you open the file interactive_leg_spring_app, there's an interactive Qt app where you can make changes to the spring parameters in real time.
It's recommended to use interactive_leg_spring_app.py

This is the workflow for choosing springs:
1. set the robots parameters inside BASE_LEG_PARAMETERS according to your robot
2. find springs from a supplier like Febrotec that have roughly the correct length for your leg segments.
3. Change around the leg parameters for the upper spring to bring the Curve for "Spring Length Knee Joint" in between the red limit lines.
4. Change the Spring Strength until the moment in the graph for the Knee joint is best compensated.
5. Repeat step 3 & 4 for the foot joint.

![Example Graph](/Graphs/images/ExampleGraphs.png)