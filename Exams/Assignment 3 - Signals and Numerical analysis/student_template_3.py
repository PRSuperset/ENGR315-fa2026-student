"""
CULMINATING ASSIGNMENT 3: Musical Note Detection

Create a program which detects the note being played from the given audio file based on its frequency.
It is up to you to employ an appropriate methodology to process the audio signal and detect the note.
The relevant data file is named "Guitar-note-1.wav" and is located in data > musical-notes.
In the same directory, we also provide a reference for the corresponding frequencies of each note.

Your code needs to be successful as well as sufficiently commented/documented to receive full credit.
We have provided a possible method for converting the .wav file to usable data below.
All file paths need to be relative and execute from this file's directory;
the Visual Studio Code setting "Python > Terminal: Execute in File Dir" 
must be enabled in File > Preferences > Settings.

See Canvas for additional requirements.
"""

from scipy.io import wavfile
from scipy.signal import find_peaks
import numpy as np
import matplotlib.pyplot as plt
import os
import pandas as pd

# Folder and reference file paths
data_folder = "../../data/musical-notes/"
reference_file = data_folder + "note-frequencies-reference.csv"

notes = pd.read_csv(reference_file)
# Remove row with Name, Hz
notes = notes.iloc[1:]
frequency_column = notes.columns[1]
note_column = notes.columns[0]
# Convert frequency column to numbers
notes[frequency_column] = pd.to_numeric(notes[frequency_column])


# loop over all .wav files in the data folder
for filename in sorted(os.listdir(data_folder)):
    if not filename.endswith(".wav"):
        continue # skip non-wav files
    # Read audio file to get sample rate and signal data
    sample_rate, signal = wavfile.read(data_folder + filename)

    # If recording has multiple channels, average them to get a single channel signal
    if len(signal.shape) > 1:
        signal = np.mean(signal, axis=1)

    # Create a time array for plotting
    time = np.arange(len(signal)) / sample_rate

    # Task 1
    # Plot Entire Signal

    plt.figure(figsize=(10, 5))
    plt.plot(time, signal, label="Original Signal")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.title(f"Amplitude of Guitar Note vs Time: {filename}")
    plt.legend()
    plt.grid()
    plt.show()

    # Task 2
    # Process the signal

    # Remove any DC offset by subtracting the mean
    # This centers the signal around zero
    processed_signal = signal - np.mean(signal)

    # Scale the signal to be between -1 and 1
    # This makes it easier to compare and plot
    processed_signal = processed_signal / np.max(np.abs(processed_signal))

    # Frequency Analysis using FFT
    # Converts signal from time to frequency domain
    N = len(processed_signal)
    fft_values = np.fft.rfft(processed_signal)
    frequencies = np.fft.rfftfreq(N, d=1/sample_rate)
    magnitude = np.abs(fft_values)

    # Ignore everything below 50 Hz (DC and low frequencies)
    magnitude[frequencies < 50] = 0

    # Find all peaks that are at least 20% as tall as the max
    # Ignores small peaks but keeps the fundamental
    peaks, _= find_peaks(magnitude, height=0.2 * np.max(magnitude))

    # The fundamental is the lowest strong peak
    # Higher peaks are multiples of the fundamental frequency (harmonics)
    peak_frequency = frequencies[peaks[0]]
    print(f"{filename}: Detected peak frequency: {peak_frequency:.2f} Hz")

    # Show Several Periods
    period = 1 / peak_frequency
    samples_to_show = int(period * sample_rate * 5)

    # Start halfway through recording where note is steady
    start = len(processed_signal) // 2
    end = start + samples_to_show
    zoom_time = np.arange(samples_to_show) / sample_rate

    # Two subplots so each signal can be seen clearly
    plt.figure(figsize=(10, 6))

    plt.subplot(2, 1, 1)
    plt.plot(zoom_time, signal[start:end], label="Original Signal")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.title(f"Original Signal (5 periods): {filename}")
    plt.legend()
    plt.grid()

    plt.subplot(2, 1, 2)
    plt.plot(zoom_time, processed_signal[start:end], color="orange", label="Processed Signal")
    plt.xlabel("Time (s)")
    plt.ylabel("Normalized Amplitude")
    plt.title(f"Processed Signal (DC removed and Scaled): {filename}")
    plt.legend()
    plt.grid()

    plt.tight_layout()
    plt.show()


    # Task 3
    # Compare Detected Frequency to Reference
    # Select note with closest frequency
    differences = np.abs(notes[frequency_column] - peak_frequency)
    closest_row = differences.idxmin()
    note = notes.loc[closest_row, note_column]
    print(f"The detected note is: {note}\n")