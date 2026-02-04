import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from mpl_toolkits.mplot3d import Axes3D
from matplotlib.colors import LightSource

# Load data
JSON_FILE = "fish_coords.json"
with open(JSON_FILE, "r") as f:
    data = json.load(f)

# Sort frames
frames = sorted(data.keys(), key=lambda x: int(x.split('_')[1]))
coords = [data[f] for f in frames]

# Filter outliers (simple heuristic: if length > 50m, it's likely noise)
filtered_coords = []
for c in coords:
    if c[3] > 50: # Length > 50m is probably wrong for a fish
        # Use previous valid or default
        if filtered_coords:
            filtered_coords.append(filtered_coords[-1])
        else:
            # Default small fish
            filtered_coords.append([c[0], c[1], c[2], 1.0, 0.5, 0.5])
    else:
        filtered_coords.append(c)
coords = filtered_coords

# Setup figure
fig = plt.figure(figsize=(12, 9))
ax = fig.add_subplot(111, projection='3d')
ax.view_init(elev=30, azim=45)

# Fish Model (Deformable Ellipsoid)
u = np.linspace(0, 2 * np.pi, 30)
v = np.linspace(0, np.pi, 20)
sphere_x = np.outer(np.cos(u), np.sin(v))
sphere_y = np.outer(np.sin(u), np.sin(v))
sphere_z = np.outer(np.ones(np.size(u)), np.cos(v))

def get_fish_mesh(x, y, z, l, h, d, heading, frame_num):
    # Base scaling
    # Orient along X initially
    sx = sphere_x * (l/2)
    sy = sphere_y * (h/2)
    sz = sphere_z * (d/2)
    
    # Add "Swimming" motion (Sine wave along body length)
    # Deform Z (width) based on X position
    swim_amp = d * 0.2 # Amplitude relative to width
    swim_freq = 2.0
    phase = frame_num * 0.5
    
    # Apply deformation before rotation
    # We want the tail to wiggle. Tail is at -x (if head is +x)
    # Let's assume head is at +x
    deformation = np.sin(sx * swim_freq + phase) * swim_amp * (sx < 0) # Wiggle mostly tail
    sz += deformation

    # Rotation
    cos_a = np.cos(heading)
    sin_a = np.sin(heading)
    
    # Rotate (x, z) around Y axis
    rx = sx * cos_a - sz * sin_a
    rz = sx * sin_a + sz * cos_a
    ry = sy
    
    return rx + x, ry + y, rz + z

def update(num):
    ax.clear()
    
    # Get current data
    c = coords[num]
    x, y, z = c[0], c[1], c[2]
    l, h, d = c[3], c[4], c[5]
    
    # Calculate Heading
    heading = 0
    if num > 0:
        prev = coords[num-1]
        dx = x - prev[0]
        dz = z - prev[2]
        if np.hypot(dx, dz) > 0.1: # Only update heading if moving
            heading = np.arctan2(dz, dx)
    elif num < len(coords)-1:
        next_c = coords[num+1]
        dx = next_c[0] - x
        dz = next_c[2] - z
        heading = np.arctan2(dz, dx)

    # Plot Fish
    fx, fy, fz = get_fish_mesh(x, y, z, l, h, d, heading, num)
    ax.plot_surface(fx, fz, fy, color='orange', edgecolor='k', linewidth=0.1, alpha=0.9)

    # Plot Sea Surface
    # Sea is a plane at Y=0 (or slightly above/below fish). 
    # Fish is at Y=0.2. Let's put sea at Y=0.5 (surface) so fish is underwater.
    sea_level = 0.5
    
    # Dynamic Sea Grid around fish
    grid_size = 10
    grid_res = 20
    sx = np.linspace(x - grid_size, x + grid_size, grid_res)
    sz = np.linspace(z - grid_size, z + grid_size, grid_res)
    SX, SZ = np.meshgrid(sx, sz)
    SY = np.ones_like(SX) * sea_level
    
    ax.plot_surface(SX, SZ, SY, color='cyan', alpha=0.3, rstride=1, cstride=1)

    # Trajectory
    # Show past path
    past_x = [p[0] for p in coords[:num+1]]
    past_z = [p[2] for p in coords[:num+1]]
    past_y = [p[1] for p in coords[:num+1]]
    # Matplotlib 3D plots (x, y, z) where z is vertical.
    # We map Data Y -> Plot Z, Data Z -> Plot Y
    ax.plot(past_x, past_z, past_y, 'r--', linewidth=1)

    # Camera Follow
    # Center on fish
    ax.set_xlim(x - 5, x + 5)
    ax.set_ylim(z - 5, z + 5)
    ax.set_zlim(0, 3) # Vertical height
    
    ax.set_xlabel("X")
    ax.set_ylabel("Z")
    ax.set_zlabel("Y")
    ax.set_title(f"Frame {num} | Pos: ({x:.1f}, {y:.1f}, {z:.1f}) | Dim: {l:.1f}x{h:.1f}x{d:.1f}")

ani = animation.FuncAnimation(fig, update, frames=len(coords), interval=100)
ani.save('fish_3d_output.gif', writer='pillow', fps=10)
print("Saved fish_3d_output.gif")
