#test360.py
import cv2
import numpy as np
import json

# ---------- INPUT / OUTPUT ----------
RADAR_VIDEO = "sonar.flv"
CAMERA_VIDEO = "camera.flv"
OUTPUT_RADAR_VIDEO = "radar_output.mp4"
OUTPUT_CAMERA_VIDEO = "camera_output.mp4"
FISH_COORDS_JSON = "f ish_coords.json"   # NEW output

# ---------- CALIBRATION ----------
PIXELS_TO_METERS_RADAR = 13.67e-3

CAMERA_FACTOR_LENGTH = 0.1675
CAMERA_FACTOR_HEIGHT = 0.1590
CAMERA_FACTOR_DEPTH = 1.2241

# ---------- PREPROCESS ----------
GAUSSIAN_BLUR = (7,7)
MEDIAN_BLUR = 5
MORPH_KERNEL = np.ones((5,5), np.uint8)
THRESH_RADAR = 50
THRESH_CAMERA = 50

BG_HISTORY = 200
BG_VAR_THRESHOLD = 16
BG_DETECT_SHADOWS = False

# ---------- BACKGROUND SUBTRACTORS ----------
radar_bg = cv2.createBackgroundSubtractorMOG2(history=BG_HISTORY, varThreshold=BG_VAR_THRESHOLD, detectShadows=BG_DETECT_SHADOWS)
cam_bg = cv2.createBackgroundSubtractorMOG2(history=BG_HISTORY, varThreshold=BG_VAR_THRESHOLD, detectShadows=BG_DETECT_SHADOWS)

cap_radar = cv2.VideoCapture(RADAR_VIDEO)
cap_cam = cv2.VideoCapture(CAMERA_VIDEO)
if not cap_radar.isOpened() or not cap_cam.isOpened():
    print("Error opening videos")
    exit()

fw_r, fh_r, fps_r = int(cap_radar.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap_radar.get(cv2.CAP_PROP_FRAME_HEIGHT)), cap_radar.get(cv2.CAP_PROP_FPS) or 25
fw_c, fh_c, fps_c = int(cap_cam.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap_cam.get(cv2.CAP_PROP_FRAME_HEIGHT)), cap_cam.get(cv2.CAP_PROP_FPS) or 25

out_radar = cv2.VideoWriter(OUTPUT_RADAR_VIDEO, cv2.VideoWriter_fourcc(*'mp4v'), fps_r, (fw_r, fh_r))
out_cam = cv2.VideoWriter(OUTPUT_CAMERA_VIDEO, cv2.VideoWriter_fourcc(*'mp4v'), fps_c, (fw_c, fh_c))


def preprocess_frame(frame, bg_sub, threshold_val):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, GAUSSIAN_BLUR, 0)
    blur = cv2.medianBlur(blur, MEDIAN_BLUR)

    # Motion mask
    fg = bg_sub.apply(blur)

    # Brightness mask
    _, th = cv2.threshold(blur, threshold_val, 255, cv2.THRESH_BINARY)

    # Combine
    mask = cv2.bitwise_and(fg, th)

    # Clean
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, MORPH_KERNEL)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, MORPH_KERNEL, iterations=2)

    return mask


# ------------------------------
#   NEW FISH TRACKING FUNCTION
# ------------------------------

prev_center = None
SMOOTH_ALPHA = 0.25

def track_fish(mask):
    """Return rotated bounding box + smoothed contour center."""
    global prev_center

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None, None, None

    # Biggest moving object
    cnt = max(contours, key=cv2.contourArea)

    # Rotated rectangle
    rect = cv2.minAreaRect(cnt)
    box = cv2.boxPoints(rect)
    box = np.intp(box)

    # Moments → fish head center
    M = cv2.moments(cnt)
    if M["m00"] != 0:
        cx = int(M["m10"] / M["m00"])
        cy = int(M["m01"] / M["m00"])
    else:
        return box, None, cnt

    # Smoothing the movement
    if prev_center is None:
        prev_center = (cx, cy)
    else:
        cx = int(SMOOTH_ALPHA * cx + (1 - SMOOTH_ALPHA) * prev_center[0])
        cy = int(SMOOTH_ALPHA * cy + (1 - SMOOTH_ALPHA) * prev_center[1])
        prev_center = (cx, cy)

    return box, (cx, cy), cnt



# -----------------------
#       MAIN LOOP
# -----------------------
fish_coords = {}          # will store fused [x, y, z] per frame
last_known = [0.0, 0.2, 0.0]  # a fallback last-known (x,y,z) in meters: y fixed at 0.2

frame_idx = 0
while True:
    ret_r, frame_r = cap_radar.read()
    ret_c, frame_c = cap_cam.read()
    if not ret_r or not ret_c:
        break

    # --- Radar ---
    mask_r = preprocess_frame(frame_r, radar_bg, THRESH_RADAR)
    box_r, center_r, cnt_r = track_fish(mask_r)

    if box_r is not None:
        cv2.drawContours(frame_r, [box_r], 0, (0,255,0), 2)
        if center_r:
            cv2.circle(frame_r, center_r, 5, (0,0,255), -1)

        # Radar dimensions from rotated box
        (x1,y1),(x2,y2),(x3,y3),(x4,y4) = box_r
        w_r = np.linalg.norm(np.array([x1,y1]) - np.array([x2,y2]))
        h_r = np.linalg.norm(np.array([x2,y2]) - np.array([x3,y3]))

        length_r = w_r * PIXELS_TO_METERS_RADAR
        height_r = h_r * PIXELS_TO_METERS_RADAR
        depth_r = height_r

        cv2.putText(frame_r, f"L:{length_r:.2f} H:{height_r:.2f} D:{depth_r:.2f}",
                    (center_r[0], center_r[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,0,255), 1)



    # --- Camera ---
    mask_c = preprocess_frame(frame_c, cam_bg, THRESH_CAMERA)
    box_c, center_c, cnt_c = track_fish(mask_c)

    if box_c is not None:
        cv2.drawContours(frame_c, [box_c], 0, (255,0,0), 2)
        if center_c:
            cv2.circle(frame_c, center_c, 5, (0,255,255), -1)

        # Measurements using rotated dims
        (x1,y1),(x2,y2),(x3,y3),(x4,y4) = box_c
        w_c = np.linalg.norm(np.array([x1,y1]) - np.array([x2,y2]))
        h_c = np.linalg.norm(np.array([x2,y2]) - np.array([x3,y3]))

        length_c = w_c * CAMERA_FACTOR_LENGTH
        height_c = h_c * CAMERA_FACTOR_HEIGHT
        depth_c = h_c * CAMERA_FACTOR_DEPTH

        cv2.putText(frame_c, f"L:{length_c:.2f} H:{height_c:.2f} D:{depth_c:.2f}",
                    (center_c[0], center_c[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,255), 1)



    # --- FUSE & SAVE coordinates ---
    # Map camera detection -> meters (x,z)
    cam_x_m = None
    cam_z_m = None
    radar_x_m = None
    radar_z_m = None

    if center_c:
        cam_x_m = (center_c[0] - fw_c/2) * CAMERA_FACTOR_LENGTH
        cam_z_m = (fh_c/2 - center_c[1]) * CAMERA_FACTOR_DEPTH

    if center_r:
        radar_x_m = (center_r[0] - fw_r/2) * PIXELS_TO_METERS_RADAR
        radar_z_m = (fh_r/2 - center_r[1]) * PIXELS_TO_METERS_RADAR

    # fuse x: prefer average if both present, else whichever exists
    if (cam_x_m is not None) and (radar_x_m is not None):
        x_3d = (cam_x_m + radar_x_m) / 2.0
    elif cam_x_m is not None:
        x_3d = cam_x_m
    elif radar_x_m is not None:
        x_3d = radar_x_m
    else:
        x_3d = last_known[0]

    # fuse z (depth) same logic
    if (cam_z_m is not None) and (radar_z_m is not None):
        z_3d = (cam_z_m + radar_z_m) / 2.0
    elif cam_z_m is not None:
        z_3d = cam_z_m
    elif radar_z_m is not None:
        z_3d = radar_z_m
    else:
        z_3d = last_known[2]

    # y is fixed (no vertical estimate), keep small constant
    y_3d = 0.2

    # save fused coordinate (meters) + dimensions
    # If we have dimensions from camera or radar, use them. Prefer camera for height/depth if available.
    # Default dims if nothing detected:
    f_len = 1.0
    f_hgt = 0.5
    f_dep = 0.5

    if center_c and 'length_c' in locals():
        f_len = length_c
        f_hgt = height_c
        f_dep = depth_c
    elif center_r and 'length_r' in locals():
        f_len = length_r
        f_hgt = height_r
        f_dep = depth_r
    
    fish_coords[f"frame_{frame_idx}"] = [float(x_3d), float(y_3d), float(z_3d), float(f_len), float(f_hgt), float(f_dep)]
    last_known = [float(x_3d), float(y_3d), float(z_3d)]

    # --- Show & Save frames (original behaviour) ---
    # Comment out OpenCV windows if running headless; keep writing videos
    cv2.imshow("Radar", frame_r)
    cv2.imshow("Camera", frame_c)
    out_radar.write(frame_r)
    out_cam.write(frame_c)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    frame_idx += 1

# Cleanup
cap_radar.release()
cap_cam.release()
out_radar.release()
out_cam.release()
cv2.destroyAllWindows()

# Save JSON coordinates
with open(FISH_COORDS_JSON, "w") as jf:
    json.dump(fish_coords, jf, indent=2)

print("Finished. Videos saved as:", OUTPUT_RADAR_VIDEO, OUTPUT_CAMERA_VIDEO)
print("Fish coordinates saved as:", FISH_COORDS_JSON)
