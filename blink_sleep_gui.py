#!/usr/bin/env python3
"""
BlinkSleep GUI - Interactive Sleep Annotation Tool
Reuses the BlinkSleepMonitor class for video processing
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import cv2
import os
import sys
from PIL import Image, ImageTk
from datetime import datetime, timedelta
from pathlib import Path
import time

# Set up project paths - this makes the code portable across machines
PROJECT_ROOT = Path(__file__).parent.resolve()
SRC_DIR = PROJECT_ROOT / "src"
DATA_DIR = PROJECT_ROOT / "working_data"
VIDEO_DIR = DATA_DIR / "Blink_Photo_Capture_Videos"
FRAMES_DIR = DATA_DIR / "sleep_frames"

# Add src directory to Python path for imports
sys.path.insert(0, str(SRC_DIR))

# Import our existing sleep monitor class
try:
    from blink_sleep_monitor import BlinkSleepMonitor, parse_pc_timestamp
except ImportError:
    # Fallback to old location if not moved yet
    sys.path.insert(0, str(PROJECT_ROOT / "Historic_Coding_Sandbox"))
    from blink_sleep_monitor import BlinkSleepMonitor, parse_pc_timestamp

class BlinkSleepGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("BlinkSleep - Sleep Pattern Annotation Tool")
        self.root.geometry("1200x800")
        
        # Initialize variables
        self.current_video_path = None
        self.video_capture = None
        self.extracted_results = None
        self.current_frame_index = 0
        self.annotations = {}  # Store annotations for each frame
        self.sleep_monitor = BlinkSleepMonitor()
        
        # Calculate local timezone offset from UTC (handles EDT/EST automatically)
        self.local_utc_offset = -time.timezone + (time.daylight * 3600)  # seconds
        self.local_utc_offset_hours = self.local_utc_offset / 3600  # convert to hours
        
        # Ensure data directories exist
        self._ensure_data_directories()
        
        self.setup_ui()
        
    def _ensure_data_directories(self):
        """Create necessary data directories if they don't exist"""
        directories = [DATA_DIR, VIDEO_DIR, FRAMES_DIR]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            
    def setup_ui(self):
        """Create the main user interface"""
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights for resizing
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # File selection section
        file_frame = ttk.LabelFrame(main_frame, text="Video Selection", padding="5")
        file_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Button(file_frame, text="Select Blink Video", 
                  command=self.select_video_file).grid(row=0, column=0, padx=(0, 10))
        
        self.file_label = ttk.Label(file_frame, text="No file selected")
        self.file_label.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Image display area
        self.image_frame = ttk.LabelFrame(main_frame, text="Current Frame", padding="5")
        self.image_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        self.image_label = ttk.Label(self.image_frame, text="Select a video file to begin")
        self.image_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Annotation panel
        annotation_frame = ttk.LabelFrame(main_frame, text="Sleep Annotation", padding="5")
        annotation_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        annotation_frame.columnconfigure(1, weight=1)
        
        # Frame info
        info_frame = ttk.Frame(annotation_frame)
        info_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        info_frame.columnconfigure(1, weight=1)
        
        ttk.Label(info_frame, text="Frame:").grid(row=0, column=0, sticky=tk.W)
        self.frame_info_label = ttk.Label(info_frame, text="0 of 0")
        self.frame_info_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(info_frame, text="Estimated Time (Local):").grid(row=1, column=0, sticky=tk.W)
        self.time_info_label = ttk.Label(info_frame, text="--:--")
        self.time_info_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0))
        
        # Annotation fields
        ttk.Label(annotation_frame, text="Clock Time Visible:").grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        self.clock_time_var = tk.StringVar()
        self.clock_time_entry = ttk.Entry(annotation_frame, textvariable=self.clock_time_var, width=20)
        self.clock_time_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(5, 0), padx=(10, 0))
        
        ttk.Label(annotation_frame, text="Sleep State:").grid(row=2, column=0, sticky=tk.W, pady=(5, 0))
        self.sleep_state_var = tk.StringVar()
        sleep_combo = ttk.Combobox(annotation_frame, textvariable=self.sleep_state_var, 
                                  values=["", "asleep", "awake", "restless", "unknown"], 
                                  state="readonly", width=18)
        sleep_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=(5, 0), padx=(10, 0))
        
        ttk.Label(annotation_frame, text="Notes:").grid(row=3, column=0, sticky=(tk.W, tk.N), pady=(5, 0))
        self.notes_text = tk.Text(annotation_frame, height=4, width=30)
        self.notes_text.grid(row=3, column=1, sticky=(tk.W, tk.E), pady=(5, 0), padx=(10, 0))
        
        # Navigation buttons
        nav_frame = ttk.Frame(annotation_frame)
        nav_frame.grid(row=4, column=0, columnspan=2, pady=(10, 0))
        
        self.prev_button = ttk.Button(nav_frame, text="← Previous", 
                                     command=self.previous_frame, state="disabled")
        self.prev_button.grid(row=0, column=0, padx=(0, 5))
        
        self.next_button = ttk.Button(nav_frame, text="Next →", 
                                     command=self.next_frame, state="disabled")
        self.next_button.grid(row=0, column=1, padx=(5, 0))
        
        # Save button
        self.save_button = ttk.Button(annotation_frame, text="Save Annotations to CSV", 
                                     command=self.save_annotations, state="disabled")
        self.save_button.grid(row=5, column=0, columnspan=2, pady=(20, 0))
        
    def select_video_file(self):
        """Open file dialog to select a Blink video file"""
        # Try the local video directory first, then fall back to project root
        if VIDEO_DIR.exists():
            initial_dir = VIDEO_DIR
        elif (PROJECT_ROOT / "Blink_Photo_Capture_Videos").exists():
            initial_dir = PROJECT_ROOT / "Blink_Photo_Capture_Videos"
        else:
            initial_dir = PROJECT_ROOT
            
        file_path = filedialog.askopenfilename(
            title="Select Blink Photo Capture Video",
            initialdir=str(initial_dir),
            filetypes=[
                ("MP4 files", "*.mp4"),
                ("All video files", "*.mp4 *.avi *.mov"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            self.load_video(file_path)
    
    def load_video(self, video_path):
        """Load and process the selected video file"""
        try:
            self.current_video_path = video_path
            self.file_label.config(text=f"Loading: {Path(video_path).name}")
            self.root.update()
            
            # Extract PC timestamp from filename (e.g., "Colorful S_2025-08-19T12_00_52_0800.mp4")
            filename = Path(video_path).stem
            
            # Try to parse timestamp from filename
            if "_2025-" in filename:
                timestamp_part = filename.split("_", 1)[1].replace("_", ":")
                timestamp_part = timestamp_part.rsplit(":", 1)[0]  # Remove timezone part
                pc_timestamp = parse_pc_timestamp(timestamp_part.replace("T", " "))
            else:
                # Fallback: ask user for timestamp
                from tkinter import simpledialog
                pc_time_str = simpledialog.askstring(
                    "PC Timestamp", 
                    "Enter when you triggered Photo Capture\n(YYYY-MM-DD HH:MM format):"
                )
                if not pc_time_str:
                    return
                pc_timestamp = parse_pc_timestamp(pc_time_str)
            
            # Process video using existing BlinkSleepMonitor
            self.extracted_results = self.sleep_monitor.extract_hourly_snapshots(
                video_path, pc_timestamp
            )
            
            # Initialize annotation tracking
            self.annotations = {}
            self.current_frame_index = 0
            
            # Update UI
            self.file_label.config(text=f"Loaded: {Path(video_path).name}")
            self.show_current_frame()
            self.update_navigation_state()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load video:\n{str(e)}")
    
    def show_current_frame(self):
        """Display the current frame and update frame info"""
        if not self.extracted_results or not self.extracted_results['snapshots']:
            return
        
        snapshot = self.extracted_results['snapshots'][self.current_frame_index]
        
        try:
            # Load the extracted frame image
            image_path = snapshot['file_path']
            if os.path.exists(image_path):
                # Load and resize image for display
                pil_image = Image.open(image_path)
                # Resize to fit display area (maintain aspect ratio)
                display_size = (600, 400)
                pil_image.thumbnail(display_size, Image.Resampling.LANCZOS)
                
                # Convert to tkinter format
                tk_image = ImageTk.PhotoImage(pil_image)
                self.image_label.config(image=tk_image, text="")
                self.image_label.image = tk_image  # Keep reference
            else:
                self.image_label.config(text=f"Image not found:\n{image_path}")
        
        except Exception as e:
            self.image_label.config(text=f"Error loading image:\n{str(e)}")
        
        # Update frame info
        total_frames = len(self.extracted_results['snapshots'])
        self.frame_info_label.config(text=f"{self.current_frame_index + 1} of {total_frames}")
        
        # Convert GMT estimated time to local time
        estimated_time_utc = datetime.fromisoformat(snapshot['estimated_capture_time'])
        estimated_time_local = estimated_time_utc + timedelta(hours=self.local_utc_offset_hours)
        self.time_info_label.config(text=estimated_time_local.strftime("%Y-%m-%d %H:%M"))
        
        # Load existing annotations for this frame
        if self.current_frame_index in self.annotations:
            ann = self.annotations[self.current_frame_index]
            self.clock_time_var.set(ann.get('clock_time', ''))
            self.sleep_state_var.set(ann.get('sleep_state', ''))
            self.notes_text.delete(1.0, tk.END)
            self.notes_text.insert(1.0, ann.get('notes', ''))
        else:
            # Clear fields for new annotation
            self.clock_time_var.set('')
            self.sleep_state_var.set('')
            self.notes_text.delete(1.0, tk.END)
    
    def save_current_annotation(self):
        """Save the current frame's annotation"""
        if self.extracted_results:
            self.annotations[self.current_frame_index] = {
                'clock_time': self.clock_time_var.get(),
                'sleep_state': self.sleep_state_var.get(),
                'notes': self.notes_text.get(1.0, tk.END).strip()
            }
    
    def previous_frame(self):
        """Navigate to previous frame"""
        if self.current_frame_index > 0:
            self.save_current_annotation()
            self.current_frame_index -= 1
            self.show_current_frame()
            self.update_navigation_state()
    
    def next_frame(self):
        """Navigate to next frame"""
        if self.extracted_results and self.current_frame_index < len(self.extracted_results['snapshots']) - 1:
            self.save_current_annotation()
            self.current_frame_index += 1
            self.show_current_frame()
            self.update_navigation_state()
    
    def update_navigation_state(self):
        """Enable/disable navigation buttons based on current position"""
        if not self.extracted_results:
            self.prev_button.config(state="disabled")
            self.next_button.config(state="disabled")
            self.save_button.config(state="disabled")
            return
        
        total_frames = len(self.extracted_results['snapshots'])
        self.prev_button.config(state="normal" if self.current_frame_index > 0 else "disabled")
        self.next_button.config(state="normal" if self.current_frame_index < total_frames - 1 else "disabled")
        self.save_button.config(state="normal")
    
    def save_annotations(self):
        """Save all annotations to CSV file"""
        if not self.extracted_results:
            return
        
        # Save current annotation first
        self.save_current_annotation()
        
        # Create CSV content
        csv_lines = ["timestamp,hour_before_pc,filename,clock_time_visible,sleep_state,notes"]
        
        for i, snapshot in enumerate(self.extracted_results['snapshots']):
            capture_time = datetime.fromisoformat(snapshot['estimated_capture_time'])
            timestamp_str = capture_time.strftime('%Y-%m-%d %H:%M')
            
            annotation = self.annotations.get(i, {})
            clock_time = annotation.get('clock_time', '')
            sleep_state = annotation.get('sleep_state', '')
            notes = annotation.get('notes', '').replace(',', ';')  # Escape commas in notes
            
            csv_line = f"{timestamp_str},{snapshot['hours_before_pc']},{snapshot['filename']},{clock_time},{sleep_state},{notes}"
            csv_lines.append(csv_line)
        
        # Save to file - default to working_data directory
        video_name = Path(self.current_video_path).stem
        default_filename = f"sleep_annotations_{video_name}.csv"
        default_path = DATA_DIR / default_filename
        
        file_path = filedialog.asksaveasfilename(
            title="Save Annotations",
            defaultextension=".csv",
            initialfile=default_filename,
            initialdir=str(DATA_DIR),
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    f.write('\n'.join(csv_lines))
                messagebox.showinfo("Success", f"Annotations saved to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save annotations:\n{str(e)}")
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()

if __name__ == "__main__":
    # Check if we can import required modules
    try:
        import cv2
        from PIL import Image, ImageTk
    except ImportError as e:
        print(f"Missing required module: {e}")
        print("Please install with: pip install -r requirements.txt")
        sys.exit(1)
    
    app = BlinkSleepGUI()
    app.run()