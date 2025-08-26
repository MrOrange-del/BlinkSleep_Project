#!/usr/bin/env python3
"""
Simplified Blink Photo Capture Extractor for Sleep Monitoring
Designed specifically for your insomnia tracking workflow

Based on analysis:
- Blink PC creates ~1fps video where each frame = 1 hourly snapshot
- Each second of video represents 1 hour of real time
- Extract frames at 1-second intervals to get hourly snapshots
"""

import cv2
import os
import json
from datetime import datetime, timedelta
from pathlib import Path
import argparse
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BlinkSleepMonitor:
    def __init__(self, output_dir: str = "sleep_frames"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
    def extract_hourly_snapshots(self, video_path: str, pc_timestamp: datetime) -> dict:
        """
        Extract hourly snapshots from Blink Photo Capture video.
        
        Args:
            video_path: Path to the Blink PC MP4 file
            pc_timestamp: When you triggered the PC compilation (live view time)
            
        Returns:
            Dictionary with extraction results and timestamps
        """
        logger.info(f"Extracting hourly snapshots from: {video_path}")
        logger.info(f"PC compilation timestamp: {pc_timestamp}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            raise ValueError(f"Cannot open video file: {video_path}")
            
        # Get video properties
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else 0
        
        logger.info(f"Video: {frame_count} frames, {fps:.2f} fps, {duration:.2f}s duration")
        
        # Extract frames at 1-second intervals (assuming each second = 1 hour of real time)
        snapshots = []
        frame_interval = max(1, int(fps))  # Extract every fps frames (1 per second), minimum 1
        
        current_frame = 0
        snapshot_count = 0
        
        while current_frame < frame_count:
            # Seek to the specific frame
            cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
            ret, frame = cap.read()
            
            if not ret:
                break
                
            # Calculate the estimated capture time (working backward from PC timestamp)
            seconds_into_video = current_frame / fps if fps > 0 else current_frame
            hours_before_pc = int(duration - seconds_into_video)  # Hours before PC compilation
            estimated_capture_time = pc_timestamp - timedelta(hours=hours_before_pc)
            
            # Create meaningful filename with timestamp
            timestamp_str = estimated_capture_time.strftime("%Y%m%d_%H%M")
            filename = f"sleep_snapshot_{timestamp_str}_frame{current_frame:03d}.jpg"
            file_path = self.output_dir / filename
            
            # Save the frame
            cv2.imwrite(str(file_path), frame)
            
            snapshot_info = {
                'frame_number': current_frame,
                'video_timestamp_seconds': seconds_into_video,
                'estimated_capture_time': estimated_capture_time.isoformat(),
                'hours_before_pc': hours_before_pc,
                'filename': filename,
                'file_path': str(file_path)
            }
            
            snapshots.append(snapshot_info)
            logger.info(f"Extracted snapshot {snapshot_count + 1}: {estimated_capture_time.strftime('%Y-%m-%d %H:%M')} -> {filename}")
            
            snapshot_count += 1
            current_frame += frame_interval
            
        cap.release()
        
        # Create results summary
        results = {
            'video_file': video_path,
            'pc_timestamp': pc_timestamp.isoformat(),
            'extraction_timestamp': datetime.now().isoformat(),
            'video_properties': {
                'fps': fps,
                'total_frames': frame_count,
                'duration_seconds': duration
            },
            'extraction_settings': {
                'frame_interval': frame_interval,
                'snapshots_extracted': len(snapshots)
            },
            'snapshots': snapshots,
            'time_range': {
                'earliest_snapshot': snapshots[0]['estimated_capture_time'] if snapshots else None,
                'latest_snapshot': snapshots[-1]['estimated_capture_time'] if snapshots else None,
                'hours_covered': len(snapshots)
            }
        }
        
        # Save metadata
        video_name = Path(video_path).stem
        metadata_file = self.output_dir / f"sleep_data_{video_name}.json"
        with open(metadata_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
            
        logger.info(f"Extracted {len(snapshots)} hourly snapshots")
        logger.info(f"Time range: {len(snapshots)} hours ending at {pc_timestamp}")
        logger.info(f"Metadata saved to: {metadata_file}")
        
        return results
        
    def create_annotation_template(self, results: dict, annotation_file: str = None) -> str:
        """
        Create a CSV template for sleep behavior annotation.
        
        Args:
            results: Results from extract_hourly_snapshots()
            annotation_file: Optional path for annotation CSV file
            
        Returns:
            Path to created annotation file
        """
        if annotation_file is None:
            video_name = Path(results['video_file']).stem
            annotation_file = self.output_dir / f"sleep_annotations_{video_name}.csv"
            
        # Create CSV header and rows
        csv_lines = [
            "timestamp,hour_before_pc,filename,sleep_state,position,movement,notes"
        ]
        
        for snapshot in results['snapshots']:
            capture_time = datetime.fromisoformat(snapshot['estimated_capture_time'])
            csv_line = f"{capture_time.strftime('%Y-%m-%d %H:%M')},{snapshot['hours_before_pc']},{snapshot['filename']},,,,"
            csv_lines.append(csv_line)
            
        # Write CSV file
        with open(annotation_file, 'w') as f:
            f.write('\n'.join(csv_lines))
            
        logger.info(f"Annotation template created: {annotation_file}")
        logger.info("Sleep status: 'asleep', 'eating', 'in bed other', 'indeterminate', 'OOB', 'reading-phone', 'reading-print', 'reading-tablet', 'vaping'")
        logger.info("Position: 'back', 'left side', 'not visible','sitting up','right side', 'standing', 'stomach'")
        logger.info("Bed light on: 'no', 'yes'")
        logger.info("Corner light on: 'no', 'yes'")

        return str(annotation_file)

def parse_pc_timestamp(timestamp_str: str) -> datetime:
    """Parse PC timestamp from various formats."""
    # Try common formats
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M",
        "%m/%d/%Y %H:%M:%S",
        "%m/%d/%Y %H:%M"
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(timestamp_str, fmt)
        except ValueError:
            continue
            
    raise ValueError(f"Unable to parse timestamp: {timestamp_str}")

def main():
    parser = argparse.ArgumentParser(description='Extract sleep monitoring snapshots from Blink Photo Capture videos')
    parser.add_argument('video_path', help='Path to Blink PC MP4 file')
    parser.add_argument('pc_time', help='When you triggered PC compilation (YYYY-MM-DD HH:MM format)')
    parser.add_argument('--output-dir', default='sleep_monitoring', help='Output directory for snapshots')
    parser.add_argument('--create-template', action='store_true', help='Create annotation CSV template')
    
    args = parser.parse_args()
    
    try:
        # Parse the PC timestamp
        pc_timestamp = parse_pc_timestamp(args.pc_time)
        
        # Create extractor
        monitor = BlinkSleepMonitor(args.output_dir)
        
        # Extract snapshots
        results = monitor.extract_hourly_snapshots(args.video_path, pc_timestamp)
        
        print(f"\n✓ Extraction completed successfully!")
        print(f"  Snapshots extracted: {len(results['snapshots'])}")
        print(f"  Time coverage: {results['time_range']['hours_covered']} hours")
        print(f"  Output directory: {monitor.output_dir}")
        
        if results['snapshots']:
            earliest = datetime.fromisoformat(results['time_range']['earliest_snapshot'])
            latest = datetime.fromisoformat(results['time_range']['latest_snapshot'])
            print(f"  Time range: {earliest.strftime('%Y-%m-%d %H:%M')} to {latest.strftime('%Y-%m-%d %H:%M')}")
        
        # Create annotation template if requested
        if args.create_template:
            template_file = monitor.create_annotation_template(results)
            print(f"\n✓ Annotation template created: {template_file}")
            print("  Edit this CSV file to label sleep states for each hourly snapshot")
            
    except Exception as e:
        logger.error(f"Error: {e}")
        return 1
        
    return 0

if __name__ == '__main__':
    exit(main())
