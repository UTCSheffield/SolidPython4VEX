# Swing Arm Assembly Guide

## Overview
The configurable swing arm assembly includes:
- **Upright beam** (C-channel or U-channel with configurable height)
- **Arm shaft** (adjustable length using VEX structural parts)
- **Motor attachment** (red motor for lift)
- **Gearing system** (motor gear meshing with upright gear for increased torque)
- **Mounting base** (platform for robot integration)

## Basic Usage

### Default Configuration
```python
from examples.swing_arm import SwingArm

arm = SwingArm()
arm.save("swing_arm.scad")
```

Creates a swing arm with:
- 1×2×35 C-channel upright (~44.45cm tall)
- 1×5×35 C-channel arm (~44.45cm reach)
- 12T motor gear → 36T upright gear (3:1 ratio)
- Mounting base included

### Customization Options

#### 1. Upright Beam Type
Choose the structural profile for the vertical member:
```python
# C-channel options
arm = SwingArm(upright_type="C_1x2x25")  # Short C-channel (~31.75cm)
arm = SwingArm(upright_type="C_1x2x35")  # Medium C-channel (~44.45cm) [Default]
arm = SwingArm(upright_type="C_1x3x35")  # Wider C-channel (~44.45cm)
arm = SwingArm(upright_type="C_1x5x25")  # Wide C-channel (~31.75cm)
arm = SwingArm(upright_type="C_1x5x35")  # Wide tall C-channel (~44.45cm)

# U-channel option
arm = SwingArm(upright_type="U_2x2x20")  # U-channel (~25.4cm)
```

#### 2. Arm Length
Configure the structural arm length using existing VEX parts:
```python
# C-channel options (same as upright)
arm = SwingArm(arm_type="C_1x2x25")  # Short arm (~31.75cm reach)
arm = SwingArm(arm_type="C_1x5x35")  # Long arm (~44.45cm reach) [Default]

# U-channel option
arm = SwingArm(arm_type="U_2x2x20")  # U-channel arm (~25.4cm reach)
```

#### 4. Gearing Ratios
Customize motor-to-upright gear ratio for different torque/speed:
```python
# Default: 3:1 ratio (good balance)
arm = SwingArm(motor_gear="12T", upright_gear="36T")

# High torque: 5:1 ratio
arm = SwingArm(motor_gear="12T", upright_gear="60T")

# 1:1 ratio (equal torque and speed)
arm = SwingArm(motor_gear="36T", upright_gear="36T")
```

Supported gears: `"12T"`, `"24T"`, `"36T"`, `"48T"`, `"60T"`, `"84T"`

#### 5. Motor Side
Specify which side the motor attaches to:
```python
arm = SwingArm(motor_side="left")   # Left side (default)
arm = SwingArm(motor_side="right")  # Right side
```

#### 6. Arm Rotation
Control the arm's initial angle (starting position):
```python
arm = SwingArm(rotation_angle=0)    # Arm at lowest position (default)
arm = SwingArm(rotation_angle=45)   # Arm raised to 45 degrees
arm = SwingArm(rotation_angle=90)   # Arm at maximum height
```

#### 7. Mounting Base
Control whether to include the base platform:
```python
arm = SwingArm(include_base=True)   # With base (default)
arm = SwingArm(include_base=False)  # Without base (for direct chassis attachment)
```

## Full Example

```python
from examples.swing_arm import SwingArm

# Create a compact intake arm
arm = SwingArm(
    upright_type="C_1x2x25",    # Short C-channel for compact height
    arm_type="C_1x5x25",        # Short arm
    motor_gear="12T",
    upright_gear="36T",         # 3:1 ratio for good balance
    rotation_angle=0,           # Start at lowest position
    motor_side="left",
    include_base=True
)

arm.save("swing_arm_v1.scad")

# Create a tall lift arm at maximum height for visualization
arm2 = SwingArm(
    upright_type="C_1x5x35",    # Tall C-channel for high reach
    arm_type="C_1x5x35",        # Long arm
    motor_gear="12T",
    upright_gear="60T",         # 5:1 ratio for high torque
    rotation_angle=90,          # Fully extended to check clearance
    include_base=True
)

arm2.save("swing_arm_v2_extended.scad")
```

## Bill of Materials

The `bom_csv()` method returns a CSV-formatted bill of materials:
```python
bom = arm.bom_csv()
print(bom)
```

Output includes:
- Structural parts (C-channel, U-channel sections)
- Bearings and spacers
- Motor and gears
- Hardware (bolts, screws, nuts)
- Base mounting plate (if included)

## Assembly Instructions

1. **Build the upright**: Stack C/U-channel sections vertically
2. **Prepare the arm**: Assemble the horizontal arm using structural sections
3. **Install gears**: Attach motor gear to motor shaft, upright gear to upright pivot
4. **Connect**: Mount arm to upright with bearings at the pivot point
5. **Add motor**: Attach red motor with proper gear mesh alignment
6. **Mount base** (if included): Attach assembly to mounting platform
7. **Install on chassis**: Bolt mounting base to robot frame

## Common Configurations

### Light Intake Arm
```python
arm = SwingArm(
    upright_type="C_1x2x25", 
    arm_type="C_1x2x25", 
    upright_gear="36T"
)
```

### Standard Lift Mechanism
```python
arm = SwingArm(
    upright_type="C_1x2x35",   # Default
    arm_type="C_1x5x35",       # Default
    motor_gear="12T",
    upright_gear="36T"         # Default 3:1
)
```

### Heavy Lift with High Torque
```python
arm = SwingArm(
    upright_type="C_1x5x35",   # Tall for high reach
    arm_type="C_1x5x35",       # Long reach
    motor_gear="12T",
    upright_gear="60T"         # 5:1 ratio for torque
)
```

### U-Channel Compact Design
```python
arm = SwingArm(
    upright_type="U_2x2x20", 
    arm_type="U_2x2x20",
    include_base=False          # For direct chassis mounting
)
```

## Notes

- Arm starts at **lowest position** by default
- Rotation angle can be animated in OpenSCAD for simulation
- All dimensions use standard VEX spacing (0.5-inch increments)
- Gears must be properly meshed during assembly
- Use washers between gears and mounting points to ensure clearance
