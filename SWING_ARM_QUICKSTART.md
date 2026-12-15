# Swing Arm - Quick Start Guide

## Installation

The swing arm is part of the SolidPython4VEX examples. Simply navigate to the repository:

```bash
cd /workspaces/SolidPython4VEX
```

## Generate Examples

Run all pre-built examples:

```bash
python examples/swing_arm.py
```

This generates 5 SCAD files in the `build/` folder.

## View in OpenSCAD

Open any generated `.scad` file in OpenSCAD (free software):

1. Download from https://openscad.org/
2. Open any `swing_arm_*.scad` file
3. Use OpenSCAD's render mode to view the 3D model
4. Rotate and zoom to inspect the design

## Basic Usage in Python

```python
from examples.swing_arm import SwingArm

# Create arm at rest (default)
arm = SwingArm()

# View height and reach at 45°
height = arm.get_tip_height_at_angle(45)
reach = arm.get_tip_reach_at_angle(45)
print(f"At 45°: {height:.1f}mm high, {reach:.1f}mm out")

# Generate SCAD file
arm.render("my_arm.scad")

# Print parts list
print(arm.bom_csv())
```

## Configuration Examples

### Default (C_1x2x35 upright + C_1x5x35 arm)
```python
arm = SwingArm()
```

### Tall upright, long arm
```python
arm = SwingArm(upright_type="C_1x5x35", arm_type="C_1x5x35")
```

### Short upright, short arm
```python
arm = SwingArm(upright_type="C_1x2x25", arm_type="C_1x2x25")
```

### At maximum height
```python
arm = SwingArm(rotation_angle=90)
```

### At intermediate angle
```python
arm = SwingArm(rotation_angle=45)
```

### Motor on the right
```python
arm = SwingArm(motor_side="right")
```

## Beam Type Reference

**Short (25 holes):**
- `C_1x2x25` - 31.75cm (12.5")
- `C_1x5x25` - 31.75cm (12.5")

**Medium/Long (35 holes):**
- `C_1x2x35` - 44.45cm (17.5") [**Default upright**]
- `C_1x3x35` - 44.45cm (17.5")
- `C_1x5x35` - 44.45cm (17.5") [**Default arm**]

**Compact (20 holes):**
- `U_2x2x20` - 25.4cm (10")

## Common Questions

**Q: What motor is used?**
A: Red V5 Smart Motor (100 RPM cartridge) - designed for high-speed vertical lift

**Q: Can I change the motor?**
A: Currently only red is supported. Contact the project to add other colors.

**Q: What's the maximum lift angle?**
A: Modeled up to 90°. Actual mechanism design may limit this.

**Q: How do I add gears or bearings?**
A: See the main project documentation. The assembly provides holes for attachment points.

**Q: Can I combine multiple arms?**
A: Yes! Use `.translate()` and `.add()` to position multiple arms in one assembly.

## For More Information

- See [SWING_ARM_README.md](../SWING_ARM_README.md) for detailed documentation
- See [examples/swing_arm.py](swing_arm.py) for the complete source code
- See [src/solidpython4vex/](../src/solidpython4vex/) for the core library

## Troubleshooting

**"Unknown beam type" error:**
- Check spelling: `C_1x2x35` (not `C_1x2x1x35`)
- Use available types: C_1x2x25, C_1x2x35, C_1x3x35, C_1x5x25, C_1x5x35, U_2x2x20

**SCAD file won't render:**
- Ensure OpenSCAD is installed
- Try `openscad build/swing_arm_rest.scad` from command line
- Check OpenSCAD console for error messages

**Missing parts in BOM:**
- BOM only includes modeled parts
- Fasteners (gears, bearings, bolts) must be added manually
- Contact the project if you need additional components modeled

---

**Ready to build!** 🚀

Pick a configuration above and start designing your VEX lift mechanism.
