#!/usr/bin/env python3
"""
Simple Blink Video Analysis - Test First
Run this to understand your video before full extraction
"""

import cv2
import os
from datetime import datetime, timedelta

def quick_video_analysis(video_path):
    """Quick analysis of Blink PC video structure."""
    
    print(f"Analyzing video: {video_path}")
    print("=" * 50)
    
    # Open video
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"ERROR: Cannot open video file: {video_path}")
        return
    
    # Get basic properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = frame_count / fps if fps > 0 else 0
    
    print(f"Video Properties:")
    print(f"  Resolution: {width} x {height}")
    print(f"  Frame Rate: {fps:.2f} fps")
    print(f"  Total Frames: {frame_count}")
    print(f"  Duration: {duration:.2f} seconds")
    print(f"  File Size: {os.path.getsize(video_path):,} bytes")
    print()
    
    # Sample a few frames to check content
    print("Sampling frames at 1-second intervals:")
    frame_interval = int(fps) if fps > 0 else 1
    
    for i in range(0, min(frame_count, 5 * frame_interval), frame_interval):
        cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ret, frame = cap.read()
        
        if ret:
            # Calculate some basic stats about the frame
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            brightness = gray.mean()
            seconds = i / fps if fps > 0 else i
            
            print(f"  Frame {i:3d} (time {seconds:4.1f}s): brightness = {brightness:5.1f}")
    
    cap.release()
    print()
    
    # Provide extraction guidance
    print("Recommended Extraction Settings:")
    if duration > 0:
        estimated_hours = int(duration)
        print(f"  Expected snapshots: ~{estimated_hours} (one per second of video)")
        print(f"  Frame interval: {frame_interval} (extract every {frame_interval} frames)")
        print(f"  Time coverage: ~{estimated_hours} hours before PC compilation")
    
    print()
    print("Next Steps:")
    print("1. Note the exact time you downloaded this PC video")
    print("2. Run full extraction with that timestamp")
    print("3. Check extracted frames to verify they show different time periods")

if __name__ == "__main__":
    # Test with your video file
    video_file = input("Enter path to your MP4 file: ").strip().strip('"')
    
    if os.path.exists(video_file):
        quick_video_analysis(video_file)
    else:
        print(f"File not found: {video_file}")
        print("Make sure to include the full path to your video file")
