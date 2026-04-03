"""
Stitching multiple channels into a stack in napari.

"""
from glob import glob
import napari
import nrrd
import numpy as np
import yaml
from itertools import cycle, islice

# Animation
from napari_animation import Animation

#------------------------------------------------------------------------------
napari_cmaps = ["blue", "yellow", "magenta", "cyan", "red", "green", "orange", "purple"]

#------------------------------------------------------------------------------
stack_path = "Stacks/Drivers"
stacks     = glob(f"{stack_path}/*.nrrd")

# Update by cycling colormap
napari_cmaps = list(islice(cycle(napari_cmaps), len(stacks)))

#------------------------------------------------------------------------------
# Store the arrays
images = []
names  = []
# Load in and add each NRRD file
for stack in stacks:
    data, header = nrrd.read(stack)
    name = stack.split("/")[-1].split(".")[0]
    # Store the data
    images.append(data)
    names.append(name)

#------------------------------------------------------------------------------
# Add the VNC
vnc, _ = nrrd.read("Stacks/VNC.nrrd")
images.append(vnc)
names.append("VNC")
# Append grey here just to keep safe for VNC
napari_cmaps.append("grey")
# Create the stack
images = np.stack(images, axis = 0)

#------------------------------------------------------------------------------
# Create Napari Viewer
viewer = napari.Viewer()
# Add the stack
viewer.add_image(images, name = names, blending = "additive", channel_axis = 0,
                 colormap = napari_cmaps, contrast_limits = [0, 255])
viewer.dims.order = (2, 1, 0)


#------------------------------------------------------------------------------
# Animation
animation = Animation(viewer)
# Set Z to 0
viewer.dims.set_current_step(2, 0)
animation.capture_keyframe()
# Set Z to last
viewer.dims.set_current_step(2, np.shape(images)[-1])
animation.capture_keyframe(steps = np.shape(images)[-1])
animation.animate("Renders/Drivers_Video.mp4", canvas_only = True,
                  quality = 9,
                  fps     = 20)

# Run in viewer if needed
#napari.run()

#------------------------------------------------------------------------------
# Store the names and cmaps
match = dict(zip(names, napari_cmaps))

# Save to YAML
yaml_path = "Renders/Color_Mapping.yaml"
with open(yaml_path, "w") as f:
    yaml.dump(match, f, default_flow_style = False, sort_keys = False)

print(f"Saved mapping to: {yaml_path}")

#------------------------------------------------------------------------------
print("\nहो गया दोस्तों!")