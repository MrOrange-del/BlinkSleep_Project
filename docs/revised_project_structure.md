# Revised Project Structure for Cloud + Local Storage

## Updated Directory Structure
```
BlinkSleep_Project/                    (SYNC TO CLOUD)
├── requirements.txt
├── README.md
├── setup_instructions.md
├── .gitignore
├── blink_sleep_gui.py
├── src/
│   └── blink_sleep_monitor.py
├── docs/
│   ├── BlinkSleep-App-Requirements.md
│   └── session_notes/
├── sample_data/                       (SYNC - small test files)
│   ├── sample_video.mp4
│   └── sample_annotations.csv
├── current_videos/                    (SYNC - recent work)
│   ├── Colorful S_2025-08-23T12_01_25_0801.mp4
│   └── Blue Leave_2025-08-24T12_30_59_0830.mp4
├── working_data/                      (LOCAL ONLY)
│   ├── sleep_frames/                  (extracted frames - can recreate)
│   ├── annotations/                   (CSV outputs)
│   └── temp_processing/
└── archive/                          (LOCAL ONLY or EXTERNAL DRIVE)
    ├── Historic_Coding_Sandbox/
    └── old_videos/
```

## Storage Strategy by File Type

### Always Sync to Cloud:
- **Source code** (src/, *.py files)
- **Documentation** (docs/, README.md)
- **Configuration** (requirements.txt, setup files)
- **Recent videos** (current_videos/ - last week or two)
- **Sample data** for testing

### Local Only:
- **Working frames** (sleep_frames/ - can be regenerated)
- **Temporary processing** files
- **Archive videos** older than 2 weeks

### Flexible Options:
- **Annotations/CSV files** - These are small, could sync or keep local
- **Archive videos** - External drive, local archive, or cloud archive folder

## Multi-Location Workflow

### Daily Work Pattern:
1. **New videos** → save to `current_videos/` (syncs automatically)
2. **Process with app** → extracts frames to local `working_data/`
3. **Save annotations** → CSV files (small, can sync)
4. **Weekly cleanup** → move older videos to archive

### Working at Different Locations:
1. **Cloud sync** provides all current code and recent videos
2. **Local processing** doesn't require internet after sync
3. **Portable drive** for accessing archived data if needed

### Storage Estimates:
- **Current videos folder**: ~500MB-2GB (manageable for cloud)
- **Working frames**: ~100MB-500MB per video (local only)
- **Archive**: Unlimited growth (external drive or local)

## Updated .gitignore Strategy

Since you're planning to start fresh with Git, the .gitignore should exclude:
- **Personal data**: videos, extracted frames
- **Secrets**: .env files, API keys
- **Generated files**: __pycache__, processed outputs
- **Local config**: machine-specific settings

## Benefits of This Approach:
- **Familiar workflow** - uses your preferred cloud storage
- **Reasonable sync sizes** - only current work videos
- **Multi-location access** - code and recent data everywhere  
- **Archive flexibility** - use external drives as you prefer
- **Git-ready** - proper exclusions for version control fresh start
