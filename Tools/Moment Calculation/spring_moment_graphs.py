# Simulation of the straight upwards movement of the Hip

import matplotlib.pyplot as plt
import numpy as np
import vector

def abs_vector2vector(abs_vector):
    return vector.obj(x= abs_vector[2]-abs_vector[0],y=abs_vector[3]-abs_vector[1])

def calculate_leg_vectors(angle_foot, leg_parameters):
    lp = leg_parameters
    angle = angle_foot
    vectors = []
    #0
    vectors.append(vector.obj(x=0, y=lp["y0_1"]))
    #1
    vectors.append(vector.obj(x=lp["s1"]*np.cos(angle), y=lp["s1"]*np.sin(angle)))
    #2
    vectors.append(vector.obj(x=-lp["y0_2"]*np.sin(angle), y=lp["y0_2"]*np.cos(angle)))
    #3
    vectors.append(vector.obj(x=-lp["s2"]*np.cos(angle), y=lp["s2"]*np.sin(angle)))
    #4
    vectors.append(vector.obj(x=lp["y0_3"]*np.sin(angle), y=lp["y0_3"]*np.cos(angle)))
    #5
    vectors.append(vector.obj(x=0, y=lp["y0_3"]))

    # Build line segments: (prev_x, prev_y, current_x, current_y)
    segments = []
    prev_vec = vector.obj(x=0, y=0)

    for vec in vectors:
        current_vec = prev_vec + vec
        segments.append([prev_vec.x, prev_vec.y, current_vec.x, current_vec.y])
        prev_vec = current_vec

    spring1_on_s1 = vectors[0]+ vector.obj(x=lp["l1_2"]*np.cos(angle), y=lp["l1_2"]*np.sin(angle))
    spring1_vec_abs = [lp["l1_1"],0,spring1_on_s1.x, spring1_on_s1.y]
    spring2_on_s2 = vector.obj(x = segments[2][2],y = segments[2][3]) + vector.obj(x=-lp["l2_2"]*np.cos(angle), y=lp["l2_2"]*np.sin(angle))
    spring2_on_s1 = vector.obj(x = segments[2][0], y = segments[2][1]) + vector.obj(x=-lp["l2_1"]*np.cos(angle), y=-lp["l2_1"]*np.sin(angle))
    spring2_vec_abs = [spring2_on_s1.x, spring2_on_s1.y, spring2_on_s2.x, spring2_on_s2.y]
    spring_vectors = [spring1_vec_abs, spring2_vec_abs]

    floor_vector = vector.obj(x=1,y=0)
    spring1_vec = abs_vector2vector(spring1_vec_abs)
    spring2_vec = abs_vector2vector(spring2_vec_abs)
    spring_angles = []
    spring_angles.append(spring1_vec.phi)
    spring_angles.append(spring1_vec.phi)
    spring_angles.append(np.pi - spring2_vec.phi)
    spring_angles.append(np.pi - spring2_vec.phi)

    return segments,spring_vectors, spring_angles


def calculate_spring_force(spring_vector, spring_parameters):
    sp = spring_parameters
    l0 = sp["l0"]
    maximalhub = sp["maximalhub"]
    max_federkraft = sp["max_federkraft"]
    federkonstante = max_federkraft / maximalhub

    spring_length = spring_vector.rho
    """
    if spring_length > l0:
        print("WARNING: Spring can't extend this far")
        return -10000
    if spring_length < l0-maximalhub:
        print("WARNING: Spring can't compress this far")
        return 10000
    """
    spring_force = (l0 - spring_length) * federkonstante
    return spring_force

def calculate_moments(angle_foot_joint,leg_parameters, spring_force1,spring_force2,phi1,phi2,phi3,phi4):
    angle = angle_foot_joint
    lp = leg_parameters
    s1 = lp["s1"]
    s2 = lp["s2"]
    sT = lp["sT"]
    FS1 = lp["FS1"]
    FM2 = lp["FM2"]
    FS2 = lp["FS2"]
    FM3 = lp["FM3"]
    FT = lp["FT"]
    l1_1 = lp["l1_1"]
    l2_1 = lp["l2_1"]
    l1_2 = lp["l1_2"]
    l2_2 = lp["l2_2"]
    y0_1 = lp["y0_1"]
    y0_2 = lp["y0_2"]
    y0_3 = lp["y0_3"]

    e1 = y0_2 * np.sin(angle)
    e2 = y0_3 * np.sin(angle)
    
    FAy = -(FT + FS2 + FM3 + FM2 - spring_force2 * np.sin(angle))
    FAx = spring_force2 * np.cos(angle)
    M2 = - spring_force2 * np.sin(phi4) * l2_2 * np.cos(angle) \
        - spring_force2 * np.cos(phi4) * l2_2 * np.sin(angle) \
        + (FT + FM3)*(s2/2*np.cos(angle) - e2) \
        + FS2 * s2/2 * np.cos(angle)
    
    M1 = FS1 * s1/2 * np.cos(angle) \
        - FAy * (s1/2 * np.cos(angle)-e1) \
        + spring_force2 * np.sin(phi3) * (s1-l2_1) * np.cos(phi3)\
        - spring_force2 * np.cos(phi3) * (s1-l2_1) * np.sin(phi3) \
        - spring_force1 * np.sin(phi2) * l1_2 * np.cos(phi2) \
        - spring_force1 * np.cos(phi2) * l1_2 * np.sin(phi2) \
        + FAx * (np.cos(angle) * y0_2 + s1 * np.sin(angle))

    M3 = FT * sT * np.cos(angle)
    #Conversion to Nm
    M2 = M2/1000
    M1 = M1/1000
    M3 = M3/1000

    return M1, M2, M3



if __name__ == "__main__":
    # All Parameter Lengths in Millimeters

    #Spring Parameters
    spring_parameters = {
        "spring2": {
            "l0": 146,
            "maximalhub": 40,
            "max_federkraft": 100,
        },
        "spring1": {
            "l0": 146,
            "maximalhub": 40,
            "max_federkraft": 100,
        },
        
    }

    # Leg Parameters
    leg_parameters = {
        #"x_max": 200,   
        "s1": 410,    #length of Leg segment 1 (foot to knee)
        "s2": 410,    #length of Leg segment 2 (knee to hip)
        "sT": 800,    #Distance of the Center of Mass of the Torso from the Hip joint
        "FS1": 58.86, #Froce from Leg Segment 1 weight
        "FM2": 10,    #Force from Knee Motor weight
        "FS2": 19.62, #Force from Leg Segment 2 weight 
        "FM3": 10,    #Force from Hip Motor weight
        "FT": 15*9.81,#Force from Torso weight 
        "l1_1": 30,  #distance from axis to the mounting point of spring1 (floor)
        "l1_2": 300,  #distance from axis to the mounting point of spring1 (s1)
        "l2_1": 30,  #distance from axis to the mounting point of spring2 (s1)
        "l2_2": 300,  #distance from axis to the mounting point of spring2 (s2)
        "y0_1": 85,   # offset between leg segments on foot joint
        "y0_2": 85,   # offset between leg segments on knee joint
        "y0_3": 85,   # offset between leg segments on hip joint
    }

    max_motor_moment = 14 # Nm


    # Plot spring length as a function of angle
    angles_knee_axis = np.linspace(0, 180, 181)
    angles_foot_axis = np.linspace(0, 90, 181)
    moments_knee = []
    moments_foot = []
    moments_hip = []
    spring1_lengths = []
    spring2_lengths = []

    for angle_deg in angles_knee_axis:
        angle_knee_joint = np.deg2rad(angle_deg)
        angle_foot_joint = angle_knee_joint/2
        segments, springVecs, springAngles  = calculate_leg_vectors(angle_foot_joint,leg_parameters)
        phi1 = springAngles[0]
        phi2 = springAngles[1]
        phi3 = springAngles[2]
        phi4 = springAngles[3]
        """
        spring_vector1, phi1, phi2 = calculate_spring_vector(
            angle_foot_joint,
            leg_parameters["l1_1"],
            leg_parameters["l1_2"],
            leg_parameters["y0_1"])
        spring_vector2, phi3, phi4 = calculate_spring_vector(
            angle_knee_joint,
            leg_parameters["l2_1"],
            leg_parameters["l2_2"],
            leg_parameters["y0_1"])
        """
        spring_force1 = calculate_spring_force(abs_vector2vector(springVecs[0]), spring_parameters["spring1"])
        spring_force2 = calculate_spring_force(abs_vector2vector(springVecs[1]), spring_parameters["spring2"])
        moment_foot, moment_knee, moment_hip = calculate_moments(angle_foot_joint,leg_parameters, spring_force1,spring_force2,phi1,phi2,phi3,phi4)
        #spring_length = np.linalg.norm(spring_vector)

        moments_knee.append(moment_knee)
        moments_foot.append(moment_foot)
        moments_hip.append(moment_hip)

        spring1_lengths.append(abs(abs_vector2vector(springVecs[0])))
        spring2_lengths.append(abs(abs_vector2vector(springVecs[1])))


    fig, axes = plt.subplots(nrows=3, ncols=2, figsize=(14, 15))

    # --- Custom Spacing Adjustment (Fixing Overlap) ---
    # Manually increase the vertical space between rows to prevent title/label overlap.
    # We adjust the spacing for all subplots on both columns.
    fig.subplots_adjust(hspace=0.5, wspace=0.25)
    leg_display_angle = np.deg2rad(10)

    # ====================================================================
    # 1. LEFT COLUMN (Plots 1, 2, 3 - Column Index 0)
    # ====================================================================

    # Plot 1: Hip Moment (Top Left - Row 0, Col 0)
    ax_hip = axes[0, 0]
    ax_hip.plot(angles_foot_axis, moments_hip)
    ax_hip.grid(True)
    ax_hip.set_xlabel("Angle (Degrees)")
    ax_hip.set_ylabel("Moment in Nm")
    ax_hip.set_title("Moment at hip joint")

    # Plot 2: Knee Moment (Middle Left - Row 1, Col 0)
    ax_knee = axes[1, 0]
    ax_knee.plot(angles_knee_axis, moments_knee)
    ax_knee.grid(True)
    ax_knee.set_xlabel("Angle (Degrees)")
    ax_knee.set_ylabel("Moment in Nm")
    ax_knee.set_title("Moment at knee joint")
    ax_knee.axhline(y=max_motor_moment, color='r', linestyle='--', linewidth=1)
    ax_knee.axhline(y=-max_motor_moment, color='r', linestyle='--', linewidth=1)
    ax_knee.axvline(x=np.rad2deg(leg_display_angle)*2, color='b', linestyle='--', linewidth=0.5)


    # Plot 3: Foot Moment (Bottom Left - Row 2, Col 0)
    ax_foot = axes[2, 0]
    ax_foot.plot(angles_foot_axis, moments_foot)
    ax_foot.grid(True)
    ax_foot.set_xlabel("Angle (Degrees)")
    ax_foot.set_ylabel("Moment in Nm")
    ax_foot.set_title("Moment at foot joint")
    ax_foot.axhline(y=max_motor_moment, color='r', linestyle='--', linewidth=1)
    ax_foot.axhline(y=-max_motor_moment, color='r', linestyle='--', linewidth=1)
    ax_foot.axvline(x=np.rad2deg(leg_display_angle), color='b', linestyle='--', linewidth=0.5)


    # ====================================================================
    # 2. RIGHT COLUMN (Plots 4 - 6 - Column Index 1)
    #    Note: These are placed in Row 1 and Row 2 for alignment.
    # ====================================================================

    # Plot 4: Spring Knee joint (Middle Right - Row 1, Col 1)
    ax_leg_display = axes[0, 1]
    segments, springVecs, _ = calculate_leg_vectors(leg_display_angle,leg_parameters)
    print(np.rad2deg(_[0]))
    print(np.rad2deg(_[1]))
    print(np.rad2deg(_[2]))
    print(np.rad2deg(_[3]))
    #draw leg
    for i, [x1, y1, x2, y2] in enumerate(segments):
        ax_leg_display.plot([x1, x2], [y1, y2], marker='o', label=f'Vec{i + 1}',color='black')
    for i, [x1, y1, x2, y2] in enumerate(springVecs):
        ax_leg_display.plot([x1, x2], [y1, y2], marker='o', label=f'Vec{i + 1}',color='blue')
    #draw floor
    ax_leg_display.plot([-200,500], [0, 0], marker='', label=f'Vec{i + 1}',color='black')
    """
    for i in range(10):
        scale = 100
        y_height = 50
        start= 200
        stop = 500
        scaled_i = scale*i
        ax_leg_display.plot([(scaled_i-start), scaled_i+y_height], [0, -y_height], marker='', label=f'Vec{i + 1}',color='black')
        """
    ax_leg_display.grid(True)
    ax_leg_display.set_xlabel("y in mm")
    ax_leg_display.set_ylabel("x in mm")
    ax_leg_display.set_title("Vector model of the leg")
    ax_leg_display.set_aspect('equal', adjustable='box')

    # Plot 5: Spring Knee Joint (Middle Right - Row 1, Col 1)
    ax_spring_knee = axes[1, 1]
    ax_spring_knee.plot(angles_knee_axis, spring2_lengths)
    ax_spring_knee.grid(True)
    ax_spring_knee.set_xlabel("Angle (Degrees)")
    ax_spring_knee.set_ylabel("Length in mm")
    ax_spring_knee.set_title("Length of Spring (knee joint)")
    ax_spring_knee.axhline(y=spring_parameters["spring2"]["l0"], color='r', linestyle='--', linewidth=1)
    ax_spring_knee.axhline(y=spring_parameters["spring2"]["l0"]-spring_parameters["spring2"]["maximalhub"], color='r', linestyle='--', linewidth=1)
    ax_spring_knee.axvline(x=np.rad2deg(leg_display_angle)*2, color='b', linestyle='--', linewidth=0.5)


    # Plot 6: Spring Fußgelenk (Bottom Right - Row 2, Col 1)
    ax_spring_foot = axes[2, 1]
    ax_spring_foot.plot(angles_foot_axis, spring1_lengths)
    ax_spring_foot.grid(True)
    ax_spring_foot.set_xlabel("Angle (Degrees)")
    ax_spring_foot.set_ylabel("Length in mm")
    ax_spring_foot.set_title("Length of Spring (foot joint)")
    ax_spring_foot.axhline(y=spring_parameters["spring1"]["l0"], color='r', linestyle='--', linewidth=1)
    ax_spring_foot.axhline(y=spring_parameters["spring1"]["l0"]-spring_parameters["spring1"]["maximalhub"], color='r', linestyle='--', linewidth=1)
    ax_spring_foot.axvline(x=np.rad2deg(leg_display_angle), color='b', linestyle='--', linewidth=0.5)


    # ====================================================================
    # 3. CLEANUP (Hiding the unused subplot at Row 0, Col 1)
    # ====================================================================

    # Hide the empty slot in the top right corner to keep the layout clean.
    axes[0, 1].axis('off')


    # Final display call
    plt.show()

def create_simulation_figure(
    leg_parameters,
    spring_parameters,
    max_motor_moment=14,
    leg_display_angle=np.deg2rad(10),
    figure=None,
):
    """
    Calculate the simulation using this module's established leg-vector and
    moment functions, and draw all six simulation panels into a Matplotlib
    Figure. Returns (figure, axes, data).

    Angles are represented in degrees on the plots, while leg_display_angle
    is supplied in radians.
    """
    import matplotlib.pyplot as plt

    angles_knee_axis = np.linspace(0, 180, 181)
    angles_foot_axis = angles_knee_axis / 2.0

    moments_knee = []
    moments_foot = []
    moments_hip = []
    spring1_lengths = []
    spring2_lengths = []

    for angle_knee_deg in angles_knee_axis:
        angle_knee = np.deg2rad(angle_knee_deg)
        angle_foot = angle_knee / 2.0

        segments, spring_vectors, spring_angles = calculate_leg_vectors(
            angle_foot, leg_parameters
        )
        phi1, phi2, phi3, phi4 = spring_angles

        spring1_vector = abs_vector2vector(spring_vectors[0])
        spring2_vector = abs_vector2vector(spring_vectors[1])

        spring_force1 = calculate_spring_force(
            spring1_vector, spring_parameters["spring1"]
        )
        spring_force2 = calculate_spring_force(
            spring2_vector, spring_parameters["spring2"]
        )

        moment_foot, moment_knee, moment_hip = calculate_moments(
            angle_foot,
            leg_parameters,
            spring_force1,
            spring_force2,
            phi1,
            phi2,
            phi3,
            phi4,
        )

        moments_foot.append(moment_foot)
        moments_knee.append(moment_knee)
        moments_hip.append(moment_hip)
        spring1_lengths.append(abs(spring1_vector))
        spring2_lengths.append(abs(spring2_vector))

    if figure is None:
        figure = plt.figure(figsize=(14, 10))
    else:
        figure.clear()

    axes = figure.subplots(nrows=3, ncols=2)
    figure.subplots_adjust(hspace=0.5, wspace=0.28, left=0.08, right=0.97,
                           top=0.95, bottom=0.07)

    ax_hip = axes[0, 0]
    ax_hip.plot(angles_foot_axis, moments_hip)
    ax_hip.grid(True)
    ax_hip.set_xlabel("Angle (Degrees)")
    ax_hip.set_ylabel("Moment in Nm")
    ax_hip.set_title("Moment at Hip Joint")

    ax_knee = axes[1, 0]
    ax_knee.plot(angles_knee_axis, moments_knee)
    ax_knee.grid(True)
    ax_knee.set_xlabel("Angle (Degrees)")
    ax_knee.set_ylabel("Moment in Nm")
    ax_knee.set_title("Moment at Knee Joint")
    ax_knee.axhline(y=max_motor_moment, color="r", linestyle="--", linewidth=1)
    ax_knee.axhline(y=-max_motor_moment, color="r", linestyle="--", linewidth=1)
    ax_knee.axvline(x=np.rad2deg(leg_display_angle) * 2, color="b",
                    linestyle="--", linewidth=0.8)

    ax_foot = axes[2, 0]
    ax_foot.plot(angles_foot_axis, moments_foot)
    ax_foot.grid(True)
    ax_foot.set_xlabel("Angle (Degrees)")
    ax_foot.set_ylabel("Moment in Nm")
    ax_foot.set_title("Moment at Foot Joint")
    ax_foot.axhline(y=max_motor_moment, color="r", linestyle="--", linewidth=1)
    ax_foot.axhline(y=-max_motor_moment, color="r", linestyle="--", linewidth=1)
    ax_foot.axvline(x=np.rad2deg(leg_display_angle), color="b",
                    linestyle="--", linewidth=0.8)

    ax_leg = axes[0, 1]
    display_segments, display_spring_vectors, _ = calculate_leg_vectors(
        leg_display_angle, leg_parameters
    )
    for i, (x1, y1, x2, y2) in enumerate(display_segments):
        ax_leg.plot([x1, x2], [y1, y2], marker="o", color="black",
                    label=f"Leg segment {i + 1}")
    for i, (x1, y1, x2, y2) in enumerate(display_spring_vectors):
        ax_leg.plot([x1, x2], [y1, y2], marker="o", color="blue",
                    label=f"Spring {i + 1}")
    ax_leg.plot([-200, 500], [0, 0], color="black")
    ax_leg.grid(True)
    ax_leg.set_xlabel("x in mm")
    ax_leg.set_ylabel("y in mm")
    ax_leg.set_title("Vector model of the leg")
    ax_leg.set_aspect("equal", adjustable="box")

    ax_spring_knee = axes[1, 1]
    ax_spring_knee.plot(angles_knee_axis, spring2_lengths)
    ax_spring_knee.grid(True)
    ax_spring_knee.set_xlabel("Angle (Degrees)")
    ax_spring_knee.set_ylabel("Length in mm")
    ax_spring_knee.set_title("Length Spring Knee Joint")
    ax_spring_knee.axhline(
        y=spring_parameters["spring2"]["l0"], color="r", linestyle="--",
        linewidth=1, label="l0"
    )
    ax_spring_knee.axhline(
        y=spring_parameters["spring2"]["l0"]
        - spring_parameters["spring2"]["maximalhub"],
        color="r", linestyle=":", linewidth=1, label="l0 - hub"
    )
    ax_spring_knee.axvline(x=np.rad2deg(leg_display_angle) * 2, color="b",
                           linestyle="--", linewidth=0.8)
    ax_spring_knee.legend(fontsize=8)

    ax_spring_foot = axes[2, 1]
    ax_spring_foot.plot(angles_foot_axis, spring1_lengths)
    ax_spring_foot.grid(True)
    ax_spring_foot.set_xlabel("Angle (Degrees)")
    ax_spring_foot.set_ylabel("Length in mm")
    ax_spring_foot.set_title("Length Spring Foot Joint")
    ax_spring_foot.axhline(
        y=spring_parameters["spring1"]["l0"], color="r", linestyle="--",
        linewidth=1, label="l0"
    )
    ax_spring_foot.axhline(
        y=spring_parameters["spring1"]["l0"]
        - spring_parameters["spring1"]["maximalhub"],
        color="r", linestyle=":", linewidth=1, label="l0 - hub"
    )
    ax_spring_foot.axvline(x=np.rad2deg(leg_display_angle), color="b",
                           linestyle="--", linewidth=0.8)
    ax_spring_foot.legend(fontsize=8)

    data = {
        "angles_knee": angles_knee_axis,
        "angles_foot": angles_foot_axis,
        "moments_knee": np.asarray(moments_knee),
        "moments_foot": np.asarray(moments_foot),
        "moments_hip": np.asarray(moments_hip),
        "spring1_lengths": np.asarray(spring1_lengths),
        "spring2_lengths": np.asarray(spring2_lengths),
        "display_segments": display_segments,
        "display_spring_vectors": display_spring_vectors,
    }
    return figure, axes, data
