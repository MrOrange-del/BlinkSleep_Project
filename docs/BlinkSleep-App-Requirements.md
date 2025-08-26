# Goal of “BlinkSleep” App: 

To characterize the sleep of a senior with MCI suffering from insomnia

# Background & Basic Strategy: 

Wearables have proven unworkable due to the senior’s inability to adhere to a wear and charging schedule. On the other hand, we (the senior’s family caregivers) have found that consumer-grade security cameras (Blink Outdoor 4, 4<sup>th</sup> generation) work well for signaling the senior’s movement within the house that we, in turn, are able to associate with events like PRN medication use. Consequently, we have, with the senior’s assent, positioned two Blink cameras in the senior’s bedroom to capture an image of the room that includes the senior’s bed and an analog wall clock.

The Blink cameras are in “Photo Capture” mode, which is designed to take a snapshot of the room every hour and output a composite video of the snapshots roughly every 24 hours. The signal to Blink to generate the Photo Capture Video is a remote camera access event via the Blink app.

Our routine, therefore, is to access camera 1 at 8:00 AM and camera 2 at 8:30 AM with the goal of having 48, half-hour shots of the senior’s room to use in logging his sleep patterns for analysis against medication use (separate log) and observable behaviors such as screen use, sleeping with the lights on etc.

# Blink Quirks We Need to Work Around:

For a variety of unknown reasons, Blink does not always perform as intended. Sometimes the same snapshot is used across two or more capture intervals. Sometimes the PhotoCapture video will be shorter or longer than the intended 24 capture events. What appears to be consistent is the output of each snapshot 24 times within a given video. For example, frames 0-23 will represent the capture output at T1, frames 24-48 will represent the capture output at T2, etc.

This unpredictable behavior introduces ambiguity in understanding exactly when each snapshot was captured. Initially, we developed an algorithm to timestamp each 24<sup>th</sup> frame counting back from the timestamp of the composite Photo Capture video. This approach does not work against phenomena such as using the t-1 snapshot for t as well. Our workaround was to place an analog wall clock in camera view. This approach allows us to determine exactly when the snapshot was taken, but introduces the need for more manual processing.

# BlinkSleep App Desired Flow:

## Manual Pre-processing:

The family user will:

1.  Access the two Blink cameras at half-hour offsets each morning to generate two PhotoCapture videos.

2.  Save the videos to the family user’s local drive with the Blink app visual timestamp added to the Blink-generated file name. Note – the time *does* seem to be encoded in the Blink-generated file name but it is not readily interpretable or meaningful to the human user who ultimately must select files for processing in the BlinkSleep app to be developed.

> File path examples:
>
> C:\BlinkSleep_ASUS\\ Colorful S_2025-08-19T12_00_52_0800.mp4  
> C:\BlinkSleep_ASUS\\ Blue Leave_2025-08-19T12_37_13_0837.mp4

## BlinkSleep App Desired Basic Functionality:

1.  User selects a video to process, review, and annotate

2.  BlinkSleep accesses the selected video and displays every 24<sup>th</sup> frame

3.  BlinkSleep prompts the user to input free text[^1] information from his visual inspection as follows:

    1.  Clock time:

    2.  Asleep/Awake:

    3.  Notes:

4.  BlinkSleep stores an identifier for the video and the user’s input for each frame for later output to a .csv file

5.  BlinkSleep prompts until all 24<sup>th</sup> frames are exhausted

6.  BlinkSleep saves the collected data to a .csv file

# Project Vision

- We are using a rapid prototyping approach.

- We want to get the process up and running to address a current backlog problem.

- We expect that we will want to modify the code iteratively over the next month of use.

[^1]: We are specifying free text input for the present as we are still evaluating what data makes sense to track categorically and what data should remain qualitative. We envision ultimately re-analysis of the output to place observations in categories where needed and to standardize human input variation (ex. 0900 vs 9AM).
