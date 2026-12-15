# Configurable Single Swing Arm Assembly

A fully-parameterized VEX robotics swing arm (single-pivot lift) that can be customized for different applications, reach distances, and mechanical advantage requirements.

## Overview

This assembly is based on the [VEX Swing Arm Design](https://kb.vex.com/hc/article_attachments/45126315964564), featuring:

- **Vertical upright member** that pivots horizontally
- **Horizontal arm member** that determines reach
- **Red V5 Smart Motor** (100 RPM) for actuation
- **Geared power transmission** (adjustable ratio for torque/speed trade-off)
- **Mounting base** for chassis integration
- **Fully customizable** using existing VEX structural parts

## Key Features

✅ **Configurable Upright Beam Types**
- C-channel with various dimensions: 1×2×25, 1×2×35, 1×3×35, 1×5×25, 1×5×35
- U-channel option: 2×2×20
- Directly affects maximum lifting height

✅ **Configurable Arm Length**
- Same structural options as upright
- Determines reach/horizontal distance

✅ **Flexible Gearing System**
- Select from 6 standard VEX gear sizes: 12T, 24T, 36T, 48T, 60T, 84T
- Pre-configured pairs: 12T motor → 36T upright (3:1), 12T motor → 60T upright (5:1)
- Adjust torque vs. speed as needed

✅ **Arm Position Visualization**
- Default position: arm at lowest point (0°)
- Can rotate to 90° to check maximum height and clearances

✅ **Automatic BOM Generation**
- Get exact parts list for any configuration
- Ready for ordering or inventory check

## Installation

The swing arm module is part of the SolidPython4VEX library. No additional installation required beyond the main library.

```python
from examples.swing_arm import SwingArm
```

## Quick Start

### Simplest Usage - Default Configuration

```python
from examples.swing_arm import SwingArm
from pathlib import Path

# Create default swing arm at rest
arm = SwingArm()

# Render to OpenSCAD file
output = Path("swing_arm.scad")
arm.render(output)
print("Rendered to", output)

# Get bill of materials
print(arm.bom_csv())
```

### Create and Visualize at Maximum Height

```python
from examples.swing_arm import SwingArm

# Arm raised to 90 degrees to check clearance and max reach
arm_raised = SwingArm(rotation_angle=90)
arm_raised.render("swing_arm_raised.scad")
```

## Customization

### Parameter Reference

| Parameter | Options | Default | Description |
|-----------|---------|---------|-------------|
| `upright_type` | C_1x2x25, C_1x2x35, C_1x3x35, C_1x5x25, C_1x5x35, U_2x2x20 | C_1x2x35 | Vertical beam type (determines height) |
| `arm_type` | Same as upright | C_1x5x35 | Horizontal beam type (determines reach) |
| `motor_gear` | 12T, 24T, 36T, 48T, 60T, 84T | 12T | Motor output shaft gear |
| `upright_gear` | 12T, 24T, 36T, 48T, 60T, 84T | 36T | Upright pivot gear (3:1 ratio by default) |
| `rotation_angle` | 0-90 | 0 | Arm angle (0° = lowest, 90° = highest) |
| `motor_side` | "left", "right" | "left" | Which side motor attaches to |
| `include_base` | True, False | True | Include mounting base platform |

### Common Configurations

#### 1. Light Intake Arm
Compact design for picking up game pieces with minimal reach.

```python
arm = SwingArm(
    upright_type="C_1x2x25",
    arm_type="C_1x2x25",
    motor_gear="12T",
    upright_gear="36T"
)
arm.render("compact_intake.scad")
```

#### 2. Standard Lift Mechanism
Good balance between reach and torque for general-purpose lifting.

```python
arm = SwingArm(
    upright_type="C_1x2x35",      # Default
    arm_type="C_1x5x35",          # Default
    motor_gear="12T",             # Default
    upright_gear="36T"            # Default (3:1 ratio)
)
arm.render("standard_lift.scad")
```

#### 3. High-Torque Heavy Lift
Maximum mechanical advantage for lifting heavy loads.

```python
arm = SwingArm(
    upright_type="C_1x5x35",
    arm_type="C_1x5x35",
    motor_gear="12T",
    upright_gear="60T",           # 5:1 ratio for high torque
    include_base=True
)
arm.render("heavy_lift.scad")
```

#### 4. High-Speed Low-Torque Arm
Faster arm movement for agile mechanisms.

```python
arm = SwingArm(
    upright_type="C_1x2x25",
    arm_type="C_1x2x25",
    motor_gear="12T",
    upright_gear="24T",           # 2:1 ratio for speed
    motor_side="right"
)
arm.render("fast_arm.scad")
```

#### 5. U-Channel Design
More rigid structure using U-channel instead of C-channel.

```python
arm = SwingArm(
    upright_type="U_2x2x20",
    arm_type="U_2x2x20",
    include_base=False             # For direct chassis mounting
)
arm.render("u_channel_arm.scad")
```

## Bill of Materials

Get a CSV-formatted parts list for your configuration:

```python
arm = SwingArm(
    upright_type="C_1x5x35",
    arm_type="C_1x5x35",
    upright_gear="60T"
)

# Print BOM to console
print(arm.bom_csv())

# Or save to file
with open("parts_list.csv", "w") as f:
    f.write(arm.bom_csv())
```

The BOM includes:
- Structural channels and plates
- Pivot shaft and bearings
- Motor and gears
- Hardware (bolts, spacers, etc.)
- Base mounting plate (if included)

## Example Builds

Pre-built examples are included to demonstrate different configurations. Generate them:

```python
from examples.swing_arm import (
    build_swing_arm_at_rest,
    build_swing_arm_at_max,
    build_swing_arm_comparison,
    build_different_uprights,
    build_different_arm_lengths,
    build_swing_arm_different_gearing
)

# Example 1: Arm at lowest position
arm = build_swing_arm_at_rest()
arm.render("example_at_rest.scad")

# Example 2: Arm at maximum height
arm = build_swing_arm_at_max()
arm.render("example_at_max.scad")

# Example 3: Multiple angles for comparison
comparison = build_swing_arm_comparison()
comparison.render("example_comparison.scad")

# Example 4: Different upright types side-by-side
uprights = build_different_uprights()
uprights.render("example_uprights.scad")

# Example 5: Different arm lengths
arms = build_different_arm_lengths()
arms.render("example_arm_lengths.scad")

# Example 6: Different gearing ratios
gearing = build_swing_arm_different_gearing()
gearing.render("example_gearing.scad")
```

## Advanced Usage

### Get Maximum Reach Height

Calculate the maximum height the arm tip can reach:

```python
arm = SwingArm(upright_type="C_1x5x35", arm_type="C_1x5x35")
max_height = arm.get_max_height()
print(f"Maximum reach height: {max_height:.2f} inches")
```

### Get Tip Position at Specific Angle

Calculate where the arm tip is at any rotation angle:

```python
arm = SwingArm()

# Height of tip at 45 degrees
height_at_45 = arm.get_tip_height_at_angle(45)
print(f"Height at 45°: {height_at_45:.2f} inches")

# Horizontal reach at 45 degrees
reach_at_45 = arm.get_tip_reach_at_angle(45)
print(f"Reach at 45°: {reach_at_45:.2f} inches")
```

### Rotate Arm Programmatically

Change the arm angle without creating a new object:

```python
arm = SwingArm()

# Rotate to 45 degrees
arm.set_arm_angle(45)
arm.render("arm_at_45.scad")

# Move to max height
arm.set_arm_angle(90)
arm.render("arm_at_90.scad")
```

## Gear Ratios Reference

| Motor Gear | Upright Gear | Ratio | Speed | Torque | Use Case |
|-----------|--------------|-------|-------|--------|----------|
| 12T | 24T | 2:1 | Fast | Low-Medium | Speed-focused mechanisms |
| 12T | 36T | 3:1 | Medium | Medium | General purpose (default) |
| 12T | 60T | 5:1 | Slow | High | Heavy lifting, stacking |
| 36T | 36T | 1:1 | Fastest | Low | Direct output, light duty |
| 24T | 36T | 1.5:1 | Fast | Low-Medium | Balanced for speed |

Lower ratios = faster movement, less torque  
Higher ratios = slower movement, more torque

## Assembly Notes

- Arm starts at **lowest position** (0°) by default
- Pivot shaft must be properly aligned with motor gear
- Ensure adequate clearance between motor gear and upright gear
- Use washers and spacers to maintain proper mesh alignment
- Apply locktite to critical fasteners to prevent loosening from vibration
- Mount base can be attached to any robot chassis with standard VEX hardware

## Structural Considerations

### Upright Types (Vertical Support)
- **C-channels**: Lighter, easier to mount components
  - 1×2: 2.56" width, standard VEX spacing
  - 1×5: 5.12" width, wider base for stability
  - Different heights: 25 holes (~31.75"), 35 holes (~44.45")
  
- **U-channels**: More rigid, better for heavy loads
  - 2×2: 2.56" width, deeper U-channel structure
  - 20 holes (~25.4" height)

### Arm Types (Horizontal Reach)
- Same options as upright
- Longer arms = greater reach but less torque
- Wider channels (1×5) = more rigidity for reaching loads

## Common Issues & Solutions

**Problem: Arm moves too slowly**
- Solution: Use smaller upright gear (12T→24T instead of 12T→36T)

**Problem: Motor stalls under load**
- Solution: Use larger upright gear (12T→60T for 5:1 ratio)

**Problem: Arm wobbles at extension**
- Solution: Use wider/stronger channel (C_1x5 or U_2x2)

**Problem: Interference with chassis**
- Solution: Adjust rotation_angle, use shorter arm_type, or move base position

## Integration with Robot Chassis

The swing arm can be attached to any robot chassis:

1. **With mounting base** (default): Bolt the base plate to your chassis frame
2. **Without base** (include_base=False): Direct bolt holes on the upright for custom mounting
3. Use VEX standard 0.5" spacing for mounting holes

## Tips & Best Practices

✅ **Start with default configuration** - It's tuned for general robotics tasks  
✅ **Test at max angle** - Always visualize at 90° to check clearances  
✅ **Consider load distribution** - Longer arms require more torque  
✅ **Use gearing strategically** - Balance your mechanism's speed vs. power needs  
✅ **Account for motor mounting** - Ensure adequate space for motor attachment  
✅ **Plan cable management** - Motor and sensor cables need clearance  
✅ **Verify mesh alignment** - Gears must have proper contact for efficiency  

## File Output

When you render an arm, it creates an OpenSCAD-compatible `.scad` file that can be:
- **Visualized** in OpenSCAD (free, open-source CAD software)
- **Exported** to STL for 3D printing reference parts
- **Shared** with team members for review
- **Modified** in OpenSCAD for further customization

## Documentation

See [SWING_ARM_GUIDE.md](./SWING_ARM_GUIDE.md) for detailed parameter reference and usage guide.

## Support & Contributing

For issues, questions, or suggestions regarding the swing arm assembly, please open an issue in the repository.

---

**Created**: November 2024  
**Part of**: SolidPython4VEX Library  
**License**: Same as main repository
