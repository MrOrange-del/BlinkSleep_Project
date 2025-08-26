# BlinkSleep - Sleep Pattern Annotation Tool

A GUI application for analyzing sleep patterns from Blink camera Photo Capture videos, designed for family caregivers monitoring seniors with sleep disorders.

## Quick Start
1. Install Python 3.8+
2. `pip install -r requirements.txt`
3. `python blink_sleep_gui.py`

## Project Structure

```
BlinkSleep_Project/
├── blink_sleep_gui.py          # Main GUI application
├── src/                        # Core modules
│   └── blink_sleep_monitor.py  # Video processing logic
├── docs/                       # Documentation and requirements
├── sample_data/                # Test files for development
├── current_videos/             # Recent videos awaiting processing
├── working_data/              # Local processing files (not synced)
│   ├── sleep_frames/          # Extracted video frames
│   ├── annotations/           # CSV output files
│   └── temp_processing/       # Temporary processing files
└── archive/                   # Historical data and old versions
    ├── old_videos/            # Processed videos moved for storage
    └── Historic_Coding_Sandbox/ # Previous development iterations
```

## Workflow

### Daily Routine
1. **Capture**: Access Blink cameras at 8:00 AM and 8:30 AM to generate Photo Capture videos
2. **Download**: Save videos to `current_videos/` with timestamp in filename
3. **Process**: Run GUI app to extract frames and annotate sleep patterns
4. **Archive**: Move processed videos to `archive/old_videos/` to keep workspace clean

### File Organization
- **current_videos/**: Videos downloaded but not yet processed
- **working_data/**: Local processing files (automatically created/managed)
- **archive/old_videos/**: Processed videos for long-term storage

## Background & Strategy

Designed for monitoring seniors with MCI and insomnia where wearables prove unworkable. Uses consumer Blink Outdoor 4 cameras in "Photo Capture" mode to generate hourly snapshots compiled into 24-hour composite videos. An analog wall clock in camera view provides timestamp verification to work around Blink's unpredictable capture timing.

## Technical Notes

- Processes every 24th frame from Blink composite videos
- Handles timezone conversion automatically
- Supports manual timestamp entry for irregular captures
- Exports annotations to CSV format for further analysis

## Dependencies

See `requirements.txt` for Python package requirements. Main dependencies:
- opencv-python (video processing)
- Pillow (image handling)  
- tkinter (GUI - included with Python)

## Documentation

- `docs/BlinkSleep-App-Requirements.md`: Detailed requirements and Blink camera quirks
- `docs/session_notes/`: Development notes and session summaries