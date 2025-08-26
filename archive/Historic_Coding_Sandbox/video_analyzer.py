#!/usr/bin/env python3
"""
Blink Photo Capture Video Structure Analyzer
Detailed analysis of MP4 structure and frame patterns
"""

import cv2
import numpy as np
import json
from pathlib import Path
import logging
from datetime import datetime, timedelta
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def analyze_video_structure(video_path: str) -> dict:
    """Comprehensive analysis of Blink PC video structure."""
    
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"Cannot open video: {video_path}")
    
    # Get basic video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = frame_count / fps if fps > 0 else 0
    
    analysis = {
        'video_properties': {
            'path': video_path,
            'fps': fps,
            'frame_count': frame_count,
            'width': width,
            'height': height,
            'duration_seconds': duration,
            'codec': 'Unknown'  # Will try to determine
        },
        'frame_analysis': {
            'unique_frames': 0,
            'duplicate_patterns': [],
            'frame_transitions': [],
            'brightness_analysis': []
        },
        'timing_analysis': {
            'expected_hourly_frames': 24,
            'actual_unique_content': 0,
            'frame_duration_seconds': 1.0 / fps if fps > 0 else 0
        }
    }
    
    # Analyze each frame
    frame_hashes = []
    brightness_values = []
    frame_differences = []
    
    logger.info(f"Analyzing {frame_count} frames...")
    
    prev_frame = None
    frame_idx = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        # Convert to grayscale for analysis
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Calculate frame hash for duplicate detection
        frame_hash = hashlib.md5(gray.tobytes()).hexdigest()
        frame_hashes.append(frame_hash)
        
        # Calculate brightness
        brightness = np.mean(gray)
        brightness_values.append(brightness)
        
        # Calculate difference from previous frame
        if prev_frame is not None:
            diff = cv2.absdiff(prev_frame, gray)
            frame_diff = np.mean(diff)
            frame_differences.append(frame_diff)
        else:
            frame_differences.append(0)
            
        # Log progress
        if frame_idx % 5 == 0:
            timestamp = frame_idx / fps if fps > 0 else frame_idx
            logger.info(f"Frame {frame_idx}: time={timestamp:.2f}s, brightness={brightness:.1f}")
            
        prev_frame = gray.copy()
        frame_idx += 1
    
    cap.release()
    
    # Analyze patterns
    unique_hashes = list(set(frame_hashes))
    analysis['frame_analysis']['unique_frames'] = len(unique_hashes)
    
    # Find duplicate patterns
    hash_counts = {}
    for i, hash_val in enumerate(frame_hashes):
        if hash_val not in hash_counts:
            hash_counts[hash_val] = []
        hash_counts[hash_val].append(i)
    
    # Identify duplicate groups
    for hash_val, frame_indices in hash_counts.items():
        if len(frame_indices) > 1:
            pattern = {
                'hash': hash_val[:8],  # Truncated for readability
                'frame_indices': frame_indices,
                'count': len(frame_indices),
                'time_positions': [idx / fps for idx in frame_indices] if fps > 0 else frame_indices
            }
            analysis['frame_analysis']['duplicate_patterns'].append(pattern)
    
    # Analyze frame transitions (where content actually changes)
    diff_threshold = 5.0  # Adjust based on your needs
    transitions = []
    
    for i, diff in enumerate(frame_differences):
        if diff > diff_threshold:
            timestamp = i / fps if fps > 0 else i
            transitions.append({
                'frame_index': i,
                'timestamp': timestamp,
                'difference_magnitude': diff
            })
    
    analysis['frame_analysis']['frame_transitions'] = transitions
    analysis['frame_analysis']['brightness_analysis'] = {
        'mean_brightness': float(np.mean(brightness_values)),
        'brightness_std': float(np.std(brightness_values)),
        'min_brightness': float(np.min(brightness_values)),
        'max_brightness': float(np.max(brightness_values)),
        'brightness_over_time': brightness_values
    }
    
    # Update timing analysis
    analysis['timing_analysis']['actual_unique_content'] = len(unique_hashes)
    
    # Estimate if this follows expected Blink PC pattern
    expected_frames = 24  # Hourly captures
    if len(unique_hashes) <= expected_frames:
        analysis['timing_analysis']['likely_hourly_pattern'] = True
        analysis['timing_analysis']['hours_represented'] = len(unique_hashes)
    else:
        analysis['timing_analysis']['likely_hourly_pattern'] = False
    
    return analysis

def generate_report(analysis: dict, output_file: str = None) -> str:
    """Generate human-readable report from analysis."""
    
    report = []
    report.append("BLINK PHOTO CAPTURE VIDEO ANALYSIS REPORT")
    report.append("=" * 50)
    report.append("")
    
    # Video properties
    props = analysis['video_properties']
    report.append("VIDEO PROPERTIES:")
    report.append(f"  File: {Path(props['path']).name}")
    report.append(f"  Dimensions: {props['width']}x{props['height']}")
    report.append(f"  Frame Rate: {props['fps']:.2f} fps")
    report.append(f"  Total Frames: {props['frame_count']}")
    report.append(f"  Duration: {props['duration_seconds']:.2f} seconds")
    report.append("")
    
    # Frame analysis
    frame_anal = analysis['frame_analysis']
    report.append("FRAME CONTENT ANALYSIS:")
    report.append(f"  Unique frames detected: {frame_anal['unique_frames']}")
    report.append(f"  Total frames in video: {props['frame_count']}")
    
    if frame_anal['unique_frames'] < props['frame_count']:
        ratio = frame_anal['unique_frames'] / props['frame_count']
        report.append(f"  Uniqueness ratio: {ratio:.3f} ({ratio*100:.1f}% unique content)")
    
    report.append("")
    
    # Duplicate patterns
    if frame_anal['duplicate_patterns']:
        report.append("DUPLICATE FRAME PATTERNS:")
        for i, pattern in enumerate(frame_anal['duplicate_patterns'][:5]):  # Show first 5
            report.append(f"  Pattern {i+1}: {pattern['count']} identical frames")
            report.append(f"    Appears at times: {[f'{t:.1f}s' for t in pattern['time_positions'][:3]]}")
    report.append("")
    
    # Timing analysis
    timing = analysis['timing_analysis']
    report.append("TIMING ANALYSIS:")
    report.append(f"  Expected for 24-hour hourly capture: 24 unique frames")
    report.append(f"  Actually found: {timing['actual_unique_content']} unique frames")
    
    if timing.get('likely_hourly_pattern'):
        report.append(f"  ✓ Appears to follow hourly pattern ({timing['hours_represented']} hours)")
    else:
        report.append("  ⚠ Does not appear to follow expected hourly pattern")
    
    report.append("")
    
    # Brightness analysis
    bright = frame_anal['brightness_analysis']
    report.append("SCENE BRIGHTNESS ANALYSIS:")
    report.append(f"  Average brightness: {bright['mean_brightness']:.1f}")
    report.append(f"  Brightness range: {bright['min_brightness']:.1f} - {bright['max_brightness']:.1f}")
    report.append(f"  Brightness variation (std): {bright['brightness_std']:.1f}")
    report.append("")
    
    # Recommendations
    report.append("RECOMMENDATIONS:")
    
    if frame_anal['unique_frames'] < 10:
        report.append("  • Very few unique frames detected - check if camera is capturing properly")
    
    if timing.get('likely_hourly_pattern'):
        report.append("  • Video appears suitable for hourly sleep monitoring")
        report.append("  • Extract unique frames and map to hourly timestamps")
    else:
        report.append("  • Video may not contain expected hourly captures")
        report.append("  • Review Blink camera Photo Capture settings")
    
    if len(frame_anal.get('frame_transitions', [])) < frame_anal['unique_frames']:
        report.append("  • Some unique frames may be very similar - consider scene ROI analysis")
    
    report_text = "\n".join(report)
    
    if output_file:
        with open(output_file, 'w') as f:
            f.write(report_text)
        logger.info(f"Report saved to: {output_file}")
    
    return report_text

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Analyze Blink Photo Capture video structure')
    parser.add_argument('video_path', help='Path to MP4 video file')
    parser.add_argument('--output-json', help='Save analysis as JSON')
    parser.add_argument('--output-report', help='Save human-readable report')
    
    args = parser.parse_args()
    
    try:
        logger.info(f"Starting analysis of: {args.video_path}")
        analysis = analyze_video_structure(args.video_path)
        
        # Generate and display report
        report = generate_report(analysis, args.output_report)
        print(report)
        
        # Save JSON if requested
        if args.output_json:
            with open(args.output_json, 'w') as f:
                json.dump(analysis, f, indent=2, default=str)
            logger.info(f"Analysis saved to: {args.output_json}")
            
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
