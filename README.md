# DSP Final Project

## Project overview

This is our final project for ELEN E4810 Digital Signal Processing. We look at how well a simple beat detector can find the heart rate in a noisy ECG, and whether FIR or IIR filtering helps. We add three kinds of noise (baseline wander, 60 Hz powerline, and muscle noise) to 21 recordings at different noise levels, filter them, detect the beats, and compare the heart rate we get to the true one. The full write-up is in the report folder.

## Dataset (source, download link, how to load)

We use the QT ECG dataset from MathWorks, which comes from the PhysioNet QT Database. It has 210 recordings (105 patients, 2 channels each), about 15 minutes each, sampled at 250 Hz, with P, QRS and T labels. The dataset is not in this repo, so you have to download it first. It is on this page: https://www.mathworks.com/help/signal/ug/data-sets-for-signal-processing.html

Put the ecg1.mat to ecg210.mat files in data/QTDataset/.

The labels come inside the .mat files in a format Python can't read, so you have to turn them into csv files once using MATLAB. The export script is src/export_labels.m. Open MATLAB in the main project folder and type export_labels, and it will write data/labels/ecg1_labels.csv and so on. After that, src/data.py loads a record and its labels with load_record(i).

## Setup

You need Python 3.12.

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

## How to run

Run these from the main folder, after the dataset and labels are in place.

python src/experiment.py (runs the whole experiment and writes results/summary.csv)
python src/fig_filter_responses.py
python src/fig_experiment_results.py
python src/fig_before_after.py

The three fig scripts make the figures in the figures folder. The check_ files in src are small tests we used while building each part.

## Folder guide

src has the code: noise.py, filters.py, detect.py, scoring.py, data.py, and experiment.py. data holds the dataset and labels (not included). results has summary.csv. figures has the pictures used in the report. report has the LaTeX paper.

## Team 

Michelle H. Mai, Sunny Hu, Navkarn Singh Daroch, Miriam C. Trujillo.

## Results

Without noise the detector is off by about 0.5 BPM on average, and 1.2% of the 10-second windows fail (error over 5 BPM). Baseline wander and powerline noise never break it, even at -20 dB. Muscle noise does: 5.3% of windows fail at -10 dB and 53% at -20 dB. The filters raise the SNR by up to about 45 dB but barely change the heart rate error. The causal IIR filter is the worst for SNR because its delay changes with frequency.

## References

See the reference list in the report.

The report is in [report/DSP_Final_Report.pdf](report/DSP_Final_Report.pdf)
