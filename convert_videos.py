import cv2
import os

def convert_video(input_path, output_path):
    print(f"Converting {input_path} to {output_path}...")
    
    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        print(f"Error: Could not open {input_path}")
        return

    # Get video properties
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    if fps == 0: fps = 30.0 # Fallback
    
    # Define codec: 'vp80' (VP8) for WebM - widely supported by browsers
    fourcc = cv2.VideoWriter_fourcc(*'vp80') 
    
    out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
    
    if not out.isOpened():
        print("Error: Could not create VideoWriter with vp80. Trying vp09...")
        fourcc = cv2.VideoWriter_fourcc(*'vp09')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
    if not out.isOpened():
        print("Error: Could not create VideoWriter.")
        return

    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        out.write(frame)
        frame_count += 1
        if frame_count % 100 == 0:
            print(f"Processed {frame_count} frames...")

    cap.release()
    out.release()
    print(f"Finished converting {input_path}. Saved to {output_path}")

if __name__ == "__main__":
    convert_video("camera_output.mp4", "camera_fixed.webm")
    convert_video("radar_output.mp4", "radar_fixed.webm")
