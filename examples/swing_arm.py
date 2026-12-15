"""A configurable swing arm (single pivot lift) for a VEX robot.

The arm rotates about a horizontal pivot axis driven by a red V5 Smart Motor.
Both the upright beam (height) and arm beam (reach) can be configured using existing channel parts.
Power is transmitted through gears, and the assembly mounts to any robot chassis.

ASSEMBLY INCLUDES:
==================
- Vertical upright beam (lifts the payload)
- Horizontal arm beam (determines reach)
- Motor (red V5 Smart Motor - 100 RPM)
- Gear train (motor gear meshed with upright gear for torque transmission)
- Pivot shaft and bearings
- Mounting base bracket (attaches to robot chassis)

BEAM TYPE SELECTION:
====================
Choose the upright and arm types from the BEAM_PARTS dictionary.
The upright determines the maximum lift height, the arm determines reach.

Available upright types (vertical member):
  "C_1x2x25"   - Short C-channel (25 holes, ~31.75cm)
  "C_1x2x35"   - Medium C-channel (35 holes, ~44.45cm) [Default]
  "C_1x3x35"   - Wider C-channel (35 holes, ~44.45cm)
  "C_1x5x25"   - Wide C-channel (25 holes, ~31.75cm)
  "C_1x5x35"   - Wide C-channel (35 holes, ~44.45cm) [Tall]
  "U_2x2x20"   - U-channel (20 holes, ~25.4cm)

Available arm types (horizontal member):
  Same options as upright types

GEAR OPTIONS:
==============
Choose gear ratio for mechanical advantage:
  "36T/12T"  - 3:1 ratio (slower, more torque)  [Default]
  "60T/12T"  - 5:1 ratio (slowest, most torque)
  "36T/36T"  - 1:1 ratio (fastest, equal torque)
  "60T/60T"  - 1:1 ratio (slowest equal ratio)

USAGE EXAMPLES:
===============
Basic usage - arm at rest with default gearing:
  arm = SwingArm()

With custom gearing (5:1 for more torque):
  arm = SwingArm(motor_gear="12T", upright_gear="60T")

Raise the arm to 45 degrees:
  arm = SwingArm(rotation_angle=45)

Maximum lift (90 degrees):
  arm = SwingArm(rotation_angle=90)

Custom configuration - tall upright with long arm and gearing:
  arm = SwingArm(upright_type="C_1x5x35", arm_type="C_1x5x35", 
                 motor_gear="12T", upright_gear="60T", rotation_angle=45)

Query arm dimensions:
  arm = SwingArm()
  print(f"Max height: {arm.get_max_height()} mm")
  print(f"Height at 45°: {arm.get_tip_height_at_angle(45)} mm")
  print(f"Reach at 45°: {arm.get_tip_reach_at_angle(45)} mm")
"""
from pathlib import Path
import math

from solidpython4vex.assembly import VEXAssembly
from solidpython4vex.axles import V5_Smart_Motor, Shaft
from solidpython4vex.motion import Disc
from solidpython4vex.structure import (
    C_Channel_1x2x1x25_Aluminum,
    C_Channel_1x2x1x35_Aluminum,
    C_Channel_1x3x1x35_Aluminum,
    C_Channel_1x5x1x25_Aluminum,
    C_Channel_1x5x1x35_Aluminum,
    U_Channel_2x2x2x20_Aluminum,
    Plate_5x25_Steel,
)


# Map beam type names to their classes
BEAM_PARTS = {
    "C_Channel_1x2x1x25": C_Channel_1x2x1x25_Aluminum,
    "C_Channel_1x2x1x35": C_Channel_1x2x1x35_Aluminum,
    "C_Channel_1x3x1x35": C_Channel_1x3x1x35_Aluminum,
    "C_Channel_1x5x1x25": C_Channel_1x5x1x25_Aluminum,
    "C_Cahnnel_1x5x1x35": C_Channel_1x5x1x35_Aluminum,
    "U_Channel_2x2x2x20": U_Channel_2x2x2x20_Aluminum,
    "C_Channel_1x2x1x25_Aluminum": C_Channel_1x2x1x25_Aluminum,
    "C_Channel_1x2x1x35_Aluminum": C_Channel_1x2x1x35_Aluminum,
    "C_Channel_1x3x1x35_Aluminum": C_Channel_1x3x1x35_Aluminum,
    "C_Channel_1x5x1x25_Aluminum": C_Channel_1x5x1x25_Aluminum,
    "C_Cahnnel_1x5x1x35_Aluminum": C_Channel_1x5x1x35_Aluminum,
    "U_Channel_2x2x2x20_Aluminum": U_Channel_2x2x2x20_Aluminum,
}

# Map gear sizes to disc names
GEAR_SIZES = {
    "12T": "276_2169_001_12T_Gear",
    "36T": "276_2169_002_36T_Gear",
    "60T": "276_2169_003_60T_Gear",
}


class SwingArm(VEXAssembly):
    """A single swing arm that rotates about a horizontal pivot with geared transmission.
    
    The arm assembly includes:
    - A vertical upright beam (C or U channel) that provides lift height
    - A horizontal arm beam (C or U channel) that provides reach
    - A horizontal pivot shaft connecting to a motor via gears
    - A red V5 Smart Motor (100 RPM cartridge) for actuation
    - Gear train (motor gear meshhed with upright gear)
    - Mounting bracket to attach to robot chassis
    
    Parameters:
    - upright_type: key from BEAM_PARTS dict (e.g., "C_1x2x35", "C_1x5x35")
                    This is the vertical member that determines maximum lift height
    - arm_type: key from BEAM_PARTS dict (e.g., "C_1x5x35")
                This is the horizontal member that determines reach/length
    - motor_gear: "12T", "36T", or "60T" - gear on motor shaft
    - upright_gear: "12T", "36T", or "60T" - gear on upright pivot
    - rotation_angle: degrees to rotate arm from lowest position (0 = lowest, up to ~90 = highest)
    - motor_side: "left" or "right" - which side of the pivot to place the motor
    - include_base: True to include mounting bracket for robot attachment
    """
    
    def __init__(self, upright_type="C_Channel_1x2x1x35", arm_type="C_Channel_1x2x1x5", 
                 motor_gear="12T", upright_gear="36T", rotation_angle=0, 
                 motor_side="left", include_base=True):
        # Validate beam types
        if upright_type not in BEAM_PARTS:
            raise ValueError(
                f"Unknown upright type '{upright_type}'. "
                f"Choose from: {list(BEAM_PARTS.keys())}"
            )
        if arm_type not in BEAM_PARTS:
            raise ValueError(
                f"Unknown arm type '{arm_type}'. "
                f"Choose from: {list(BEAM_PARTS.keys())}"
            )
        
        # Validate gear types
        if motor_gear not in GEAR_SIZES:
            raise ValueError(
                f"Unknown motor_gear '{motor_gear}'. "
                f"Choose from: {list(GEAR_SIZES.keys())}"
            )
        if upright_gear not in GEAR_SIZES:
            raise ValueError(
                f"Unknown upright_gear '{upright_gear}'. "
                f"Choose from: {list(GEAR_SIZES.keys())}"
            )
        
        self.upright_type = upright_type
        self.arm_type = arm_type
        self.motor_gear_size = motor_gear
        self.upright_gear_size = upright_gear
        self.rotation_angle = rotation_angle
        self.motor_side = motor_side
        self.include_base = include_base
        
        # Create the upright (vertical member) and arm (horizontal member) beams
        upright_class = BEAM_PARTS[upright_type]
        arm_class = BEAM_PARTS[arm_type]
        
        self.upright = upright_class()
        self.arm = arm_class()
        
        # Create the gears
        self.motor_gear = Disc(GEAR_SIZES[motor_gear])
        self.upright_gear = Disc(GEAR_SIZES[upright_gear])
        
        # Create the pivot shaft (positioned horizontally at the base of the arm)
        self.shaft = Shaft(3)  # 3-inch shaft for the pivot
        
        # Create the red motor (100 RPM cartridge)
        self.motor = V5_Smart_Motor("red")
        
        # Create mounting base if requested
        if include_base:
            self.base = Plate_5x25_Steel()
        else:
            self.base = None
        
        # Create the main assembly
        self._build_assembly()
    
    def _build_assembly(self):
        """Build the swing arm assembly with all components."""
        # Pivot point is at the origin (0, 0, 0)
        
        # Build the upright (vertical member) with pivot at base
        upright_part = self.upright.translate(0, 0, self.upright.length / 2)
        
        # Build the arm beam (horizontal member extending from pivot)
        arm_part = self.arm.translate(self.arm.length / 2, 0, 0)
        
        # Build pivot components at the origin
        # Gears mesh along the Z-axis (vertical), offset in Y (front/back)
        
        # Motor gear: offset toward motor side along Y-axis
        motor_gear_y_offset = 2 if self.motor_side == "left" else -2
        motor_gear_part = self.motor_gear.translate(0, motor_gear_y_offset, 0)
        
        # Upright gear: offset opposite side, meshes with motor gear
        upright_gear_y_offset = -motor_gear_y_offset
        upright_gear_part = self.upright_gear.translate(0, upright_gear_y_offset, 0)
        
        # Combine all parts
        combined = upright_part.add(arm_part)
        combined = combined.add(motor_gear_part)
        combined = combined.add(upright_gear_part)
        
        # Add the pivot shaft (horizontal, along Y-axis)
        shaft_part = self.shaft.translate(0, -self.shaft.LENGTH / 2, 0)
        combined = combined.add(shaft_part)
        
        # Add the motor (positioned at pivot, offset on Y-axis to clear gears)
        # Motor mounts beside the upright gear
        motor_y_offset = 5 if self.motor_side == "left" else -5
        motor_part = self.motor.translate(0, motor_y_offset, 0)
        combined = combined.add(motor_part)
        
        # Apply rotation about the Y-axis (pivot motion - arm swings up/down)
        # This creates the swing motion
        if self.rotation_angle != 0:
            combined = combined.rotate(axis="y", degrees=self.rotation_angle)
        
        # Add mounting base if included
        if self.include_base:
            # Position base below the pivot point
            base_z_offset = -20  # Below the pivot
            base_part = self.base.translate(0, 0, base_z_offset)
            combined = combined.add(base_part)
        
        # Copy the combined assembly's shape and holes
        self.shape = combined.shape
        self.holes = combined.holes
        self.taken = combined.taken
    
    def set_arm_angle(self, angle):
        """Return a new SwingArm positioned at the specified angle.
        
        angle: degrees from horizontal (0 = lowest, positive = lifted)
        """
        return SwingArm(
            upright_type=self.upright_type,
            arm_type=self.arm_type,
            motor_gear=self.motor_gear_size,
            upright_gear=self.upright_gear_size,
            rotation_angle=angle,
            motor_side=self.motor_side,
            include_base=self.include_base
        )
    
    def get_max_height(self):
        """Return the maximum height the arm can reach in mm.
        
        Maximum occurs when arm is vertical (90 degrees).
        """
        return self.upright.length
    
    def get_tip_height_at_angle(self, angle):
        """Return the height of the arm's tip above the pivot at a given angle in degrees.
        
        This is the vertical component of the arm reach.
        """
        # Height above pivot as function of angle
        height = self.upright.length * math.sin(math.radians(angle))
        return height
    
    def get_tip_reach_at_angle(self, angle):
        """Return the horizontal reach of the arm's tip at a given angle in degrees.
        
        This is the horizontal component of the arm reach.
        """
        # Horizontal reach as function of angle (how far out from the pivot)
        reach = self.arm.length * math.cos(math.radians(angle))
        return reach


def build_swing_arm_at_rest():
    """Build a swing arm at its lowest position (angle=0) with gears and mounting base."""
    return SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=0, 
        motor_side="left",
        include_base=True
    )


def build_swing_arm_at_max():
    """Build a swing arm at its maximum height (angle~90) with gears and base."""
    return SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=85, 
        motor_side="left",
        include_base=True
    )


def build_swing_arm_comparison():
    """Build multiple swing arms at different angles for comparison."""
    combined = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=0, 
        motor_side="left",
        include_base=True
    )
    
    # Add arms at 45 degrees and 85 degrees offset in X for visibility
    arm_45 = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    ).translate(400, 0, 0)
    
    arm_85 = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=85, 
        motor_side="left",
        include_base=True
    ).translate(800, 0, 0)
    
    return combined.add(arm_45).add(arm_85)


def build_different_uprights():
    """Build swing arms with different upright heights to compare."""
    # Short upright
    short = SwingArm(
        upright_type="C_1x2x25", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    )
    
    # Medium upright
    medium = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    ).translate(600, 0, 0)
    
    # Tall upright
    tall = SwingArm(
        upright_type="C_1x5x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    ).translate(1200, 0, 0)
    
    return short.add(medium).add(tall)


def build_different_arm_lengths():
    """Build swing arms with different arm reaches to compare."""
    # Short arm
    short_arm = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x2x25", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    )
    
    # Medium arm
    medium_arm = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x25", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    ).translate(400, 0, 0)
    
    # Long arm
    long_arm = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    ).translate(800, 0, 0)
    
    return short_arm.add(medium_arm).add(long_arm)


def build_swing_arm_different_gearing():
    """Build swing arms with different gear ratios to compare."""
    # 1:1 ratio (fast, equal torque)
    ratio_1_1 = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="36T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    )
    
    # 3:1 ratio (default, balanced)
    ratio_3_1 = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="36T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    ).translate(400, 0, 0)
    
    # 5:1 ratio (slow, most torque)
    ratio_5_1 = SwingArm(
        upright_type="C_1x2x35", 
        arm_type="C_1x5x35", 
        motor_gear="12T",
        upright_gear="60T",
        rotation_angle=45, 
        motor_side="left",
        include_base=True
    ).translate(800, 0, 0)
    
    return ratio_1_1.add(ratio_3_1).add(ratio_5_1)


if __name__ == "__main__":
    build = Path(__file__).resolve().parents[1] / "build"
    build.mkdir(parents=True, exist_ok=True)
    
    # Build all examples
    examples = [
        ("swing_arm_rest", build_swing_arm_at_rest),
        ("swing_arm_max", build_swing_arm_at_max),
        ("swing_arm_comparison", build_swing_arm_comparison),
        ("swing_arm_different_uprights", build_different_uprights),
        ("swing_arm_different_arm_lengths", build_different_arm_lengths),
        ("swing_arm_different_gearing", build_swing_arm_different_gearing),
    ]
    
    for name, make in examples:
        arm = make()
        output = build / f"{name}.scad"
        arm.render(output)
        print(f"Wrote {output}")
        print(arm.bom_csv())
        print()
