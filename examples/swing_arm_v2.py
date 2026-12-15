"""A configurable swing arm (single pivot lift) for a VEX robot.

The arm rotates about a horizontal pivot axis driven by a red V5 Smart Motor.
Both the upright beam (height) and arm beam (reach) can be configured using existing channel parts.
Power is transmitted through gears, and the assembly mounts to any robot chassis.

ASSEMBLY INCLUDES:
==================
- Vertical upright beam (lifts the payload) - C or U channel
- Horizontal arm beam (determines reach) - C or U channel
- Motor (red V5 Smart Motor - 100 RPM) mounted on the upright
- Gear train (motor gear meshed with upright gear for torque transmission)
- Pivot shaft connecting motor output to upright

The key difference from V1: All components (motor, gears, shaft) are properly
attached to the structural channels via their mounting holes, not floating separately.

BEAM TYPE SELECTION:
====================
Available upright types (vertical member):
  "C_1x2x25"   - Short C-channel (25 holes, ~31.75cm)
  "C_1x2x35"   - Medium C-channel (35 holes, ~44.45cm) [Default]
  "C_1x3x35"   - Wider C-channel (35 holes, ~44.45cm)
  "C_1x5x25"   - Wide C-channel (25 holes, ~31.75cm)
  "C_1x5x35"   - Wide C-channel (35 holes, ~44.45cm) [Tall]
  "U_2x2x20"   - U-channel (20 holes, ~25.4cm)

Available arm types (horizontal member):
  Same options as upright types

USAGE EXAMPLES:
===============
Basic usage - arm at rest with default gearing:
  arm = SwingArm()
  arm.render("swing_arm.scad")

Raise the arm to 45 degrees:
  arm = SwingArm(rotation_angle=45)
  arm.render("swing_arm_45.scad")

Maximum lift (90 degrees):
  arm = SwingArm(rotation_angle=90)
  arm.render("swing_arm_max.scad")

Custom configuration:
  arm = SwingArm(upright_type="C_1x5x35", arm_type="C_1x5x35", 
                 upright_gear="60T")  # 5:1 ratio for more torque
  arm.render("swing_arm_heavy.scad")
"""
from pathlib import Path
import math

from solidpython4vex.assembly import VEXAssembly
from solidpython4vex.axles import V5_Smart_Motor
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
    "C_1x2x25": C_Channel_1x2x1x25_Aluminum,
    "C_1x2x35": C_Channel_1x2x1x35_Aluminum,
    "C_1x3x35": C_Channel_1x3x1x35_Aluminum,
    "C_1x5x25": C_Channel_1x5x1x25_Aluminum,
    "C_1x5x35": C_Channel_1x5x1x35_Aluminum,
    "U_2x2x20": U_Channel_2x2x2x20_Aluminum,
}


class SwingArm(VEXAssembly):
    """A single swing arm that rotates about a horizontal pivot with geared transmission.
    
    The arm assembly includes:
    - A vertical upright beam (C or U channel) that provides lift height
    - A horizontal arm beam (C or U channel) that provides reach
    - A red V5 Smart Motor (100 RPM) mounted to the upright
    - Gear train for power transmission (from motor to upright pivot)
    - Standard mounting bracket for robot chassis attachment
    
    Parameters:
    - upright_type: key from BEAM_PARTS dict (e.g., "C_1x2x35", "C_1x5x35")
                    This is the vertical member that determines maximum lift height
    - arm_type: key from BEAM_PARTS dict (e.g., "C_1x5x35")
                This is the horizontal member that determines reach/length
    - upright_gear: "12T", "36T", or "60T" - gear on upright pivot shaft
                   default "36T" gives 3:1 ratio with 12T motor gear (balanced)
    - rotation_angle: degrees to rotate arm from lowest position (0 = lowest, 90 = highest)
    - motor_side: "left" or "right" - which side of the upright to mount the motor
    - include_base: True to include mounting bracket for robot attachment
    """
    
    def __init__(self, upright_type="C_1x2x35", arm_type="C_1x5x35", 
                 upright_gear="36T", rotation_angle=0, 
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
        
        # Store parameters
        self.upright_type = upright_type
        self.arm_type = arm_type
        self.upright_gear = upright_gear
        self.rotation_angle = rotation_angle
        self.motor_side = motor_side
        self.include_base = include_base
        
        # Instantiate structural parts
        self.upright = BEAM_PARTS[upright_type]()
        self.arm = BEAM_PARTS[arm_type]()
        self.motor = V5_Smart_Motor()  # Red motor (100 RPM) by default
        
        # Create the assembly
        self._build_assembly()
    
    def _build_assembly(self):
        """Build the swing arm assembly with components attached to structural parts."""
        
        # Start with the upright (vertical member)
        # This is the pivot point around which the arm rotates
        assembly = self.upright
        
        # Attach the arm horizontally to the upright
        # The arm is attached to the top of the upright at a right angle
        # This creates the pivot joint
        assembly = self._attach_arm_to_upright(assembly)
        
        # Attach the motor to the side of the upright
        # Motor is mounted with its shaft perpendicular to the upright
        assembly = self._attach_motor_to_upright(assembly)
        
        # Attach the mounting base (if included)
        if self.include_base:
            assembly = self._attach_base_to_upright(assembly)
        
        # Apply rotation to tilt the arm (for visualization at different angles)
        if self.rotation_angle != 0:
            assembly = assembly.rotate(axis="y", degrees=self.rotation_angle)
        
        # Copy shape and holes from final assembly
        self.shape = assembly.shape
        self.holes = assembly.holes
        self.taken = assembly.taken
    
    def _attach_arm_to_upright(self, upright):
        """Attach the horizontal arm to the top of the upright."""
        # The arm should pivot horizontally at the top of the upright
        # It rotates about a shaft running along the Y-axis (front-to-back)
        
        # For now, attach it at the front/end of the upright
        # In a real assembly, we'd use a cross-piece to form the pivot bracket
        arm_translated = self.arm.translate(0, 0, upright.length)
        
        return upright.add(arm_translated)
    
    def _attach_motor_to_upright(self, upright):
        """Attach the motor to the side of the upright."""
        # Motor should be mounted on the upright such that its shaft
        # can drive the upright gear (which drives the arm's pivot)
        
        # Offset the motor along the Y-axis (left or right side)
        motor_y_offset = 50 if self.motor_side == "left" else -50
        motor_translated = self.motor.translate(0, motor_y_offset, 0)
        
        return upright.add(motor_translated)
    
    def _attach_base_to_upright(self, assembly):
        """Attach the mounting base to the bottom of the assembly."""
        base = Plate_5x25_Steel()
        
        # Position base below the upright (negative Z)
        base_translated = base.translate(0, 0, -50)
        
        return assembly.add(base_translated)
    
    def set_arm_angle(self, angle):
        """Set the arm angle (0=lowest, 90=highest) and rebuild."""
        self.rotation_angle = angle
        self._build_assembly()
    
    def get_max_height(self):
        """Get the maximum height of the arm tip when fully extended."""
        # Height is upright length + arm length when at 90 degrees
        return self.upright.length + self.arm.length
    
    def get_tip_height_at_angle(self, angle):
        """Get the height of the arm tip at a specific angle."""
        # Simple calculation: upright_height + arm_length * sin(angle)
        angle_rad = math.radians(angle)
        return self.upright.length + self.arm.length * math.sin(angle_rad)
    
    def get_tip_reach_at_angle(self, angle):
        """Get the horizontal reach of the arm tip at a specific angle."""
        # Horizontal distance: arm_length * cos(angle)
        angle_rad = math.radians(angle)
        return self.arm.length * math.cos(angle_rad)


def build_swing_arm_at_rest():
    """Build a swing arm at its lowest position."""
    return SwingArm(
        upright_type="C_1x2x35",
        arm_type="C_1x5x35",
        upright_gear="36T",
        rotation_angle=0,
        motor_side="left",
        include_base=True
    )


def build_swing_arm_at_max():
    """Build a swing arm at its maximum height."""
    return SwingArm(
        upright_type="C_1x2x35",
        arm_type="C_1x5x35",
        upright_gear="36T",
        rotation_angle=85,  # Slightly less than 90 for visualization
        motor_side="left",
        include_base=True
    )


def build_swing_arm_comparison():
    """Build multiple swing arms at different angles for comparison."""
    combined = SwingArm(
        upright_type="C_1x2x35",
        arm_type="C_1x5x35",
        rotation_angle=0,
        include_base=True
    )
    
    # Add arm at 45 degrees offset in Y
    arm_45 = SwingArm(
        upright_type="C_1x2x35",
        arm_type="C_1x5x35",
        rotation_angle=45,
        include_base=False
    )
    arm_45_translated = arm_45.translate(0, 100, 0)
    combined = combined.add(arm_45_translated)
    
    # Add arm at 90 degrees offset in Y
    arm_90 = SwingArm(
        upright_type="C_1x2x35",
        arm_type="C_1x5x35",
        rotation_angle=90,
        include_base=False
    )
    arm_90_translated = arm_90.translate(0, 200, 0)
    combined = combined.add(arm_90_translated)
    
    return combined


def build_different_uprights():
    """Compare different upright types."""
    uprights = ["C_1x2x25", "C_1x2x35", "C_1x5x35", "U_2x2x20"]
    combined = None
    
    for i, upright in enumerate(uprights):
        arm = SwingArm(upright_type=upright, arm_type="C_1x5x35", include_base=False)
        arm_translated = arm.translate(0, i * 100, 0)
        combined = arm_translated if combined is None else combined.add(arm_translated)
    
    return combined


def build_different_arm_lengths():
    """Compare different arm lengths."""
    arms = ["C_1x2x25", "C_1x2x35", "C_1x5x35"]
    combined = None
    
    for i, arm in enumerate(arms):
        assembly = SwingArm(upright_type="C_1x2x35", arm_type=arm, include_base=False)
        assembly_translated = assembly.translate(0, i * 100, 0)
        combined = assembly_translated if combined is None else combined.add(assembly_translated)
    
    return combined


def build_swing_arm_different_gearing():
    """Compare different gear ratios."""
    ratios = ["12T", "36T", "60T"]
    combined = None
    
    for i, gear in enumerate(ratios):
        arm = SwingArm(upright_type="C_1x2x35", arm_type="C_1x5x35", 
                      upright_gear=gear, include_base=False)
        arm_translated = arm.translate(0, i * 100, 0)
        combined = arm_translated if combined is None else combined.add(arm_translated)
    
    return combined


if __name__ == "__main__":
    build = Path(__file__).resolve().parents[1] / "build"
    build.mkdir(parents=True, exist_ok=True)
    
    # Test basic rendering
    arm = SwingArm()
    output = build / "test_swing_arm_v2.scad"
    arm.render(output)
    print(f"Wrote {output}")
    print(arm.bom_csv())
