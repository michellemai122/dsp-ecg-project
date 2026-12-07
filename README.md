## Project overview

This project finds heartbeats in ECG signals and works out heart rate in beats per minute (BPM). We then add three kinds of noise to the signal (baseline wander, powerline hum, and muscle noise), clean it with FIR and IIR filters, and check how much the noise changes the BPM we measure.

The main result is that baseline wander and powerline noise never break the heartbeat detector, but muscle noise does once it gets strong. Filters raise the signal quality a lot, but they barely help the BPM in that case. We also found that a causal IIR filter can make the signal worse because it delays different frequencies by different amounts.

## Dataset

We use the QT ECG dataset from MathWorks, which is built from the PhysioNet QT Database. Download it here: https://www.mathworks.com/supportfiles/SPT/data/QTDatabaseECGData.zip. The original source is https://www.physionet.org/physiobank/database/qtdb/.

It has 105 patients with 2 channels each, so 210 files named ecg1.mat to ecg210.mat. Each file is about 15 minutes of ECG sampled at 250 Hz, with automatic labels for the P, QRS and T waves. The labels were made by an algorithm, not checked by a person.

The data is not in this repo, so you need to download it yourself, unzip it, and put the 210 .mat files in a folder called data/QTDataset/.

## Setup

You need Python 3 and MATLAB. Python reads the signals, but the labels are saved in a MATLAB table that Python cannot open, so MATLAB is used once to turn them into CSV files.

First install the Python packages:

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

Then open a terminal in the data folder and run this once. It creates data/labels/ with one CSV per record. On a Mac with an Apple chip, put arch -x86_64 in front of the MATLAB path.

matlab -batch "if ~exist('labels','dir'), mkdir('labels'); end; f=dir('QTDataset/ecg*.mat'); for i=1:numel(f), s=load(fullfile('QTDataset',f(i).name),'signalRegionLabels'); writetable(s.signalRegionLabels, fullfile('labels',[erase(f(i).name,'.mat') '_labels.csv'])); end; disp(numel(f))"

It should print 210 when it finishes.

## How to run

Run these from the main project folder, with the virtual environment turned on.

python src/experiment.py

This runs the full experiment on 21 patients and takes about a minute. It saves the results table to results/summary.csv. The figures are made by these scripts, and each one saves a picture in figures/:

python src/check_spectra.py
python src/fig_filter_responses.py
python src/fig_experiment_results.py
python src/fig_before_after.py

## Folder guide

src/ has all the code: noise.py adds the noise, filters.py has the FIR and IIR filters, detect.py finds the beats and computes BPM, scoring.py measures SNR and BPM error, and experiment.py runs everything together. figures/ has the pictures for the report. results/ has the results table. report/ has the LaTeX report. data/ is where you put the dataset.

## Team and roles

[Name]: [what they did]
[Name]: [what they did]
[Name]: [what they did]
[Name]: [what they did]

## Results

We tested noise from 10 dB down to -20 dB SNR on 21 patients, split into 10 second windows. A window counts as a failure if the BPM is more than 5 off. Even on clean ECG about 1% of windows fail, so that is the baseline.

Baseline wander and powerline noise stayed at that baseline at every level, because the detector's own 5 to 15 Hz band-pass already removes them. Muscle noise was the only one that broke it: about 5% of windows failed at -10 dB and about 53% at -20 dB. The muscle filters raised the SNR by around 10 dB but barely changed the BPM, because muscle noise overlaps the frequencies of the heartbeat.

FIR filters keep the shape of the heartbeat but delay the signal by a fixed amount. IIR filters are sharper but delay each frequency differently, and in our tests the causal IIR was the worst option. Full numbers are in results/summary.csv.

## References

[Dataset page]
Oppenheim and Schafer, Discrete-Time Signal Processing, 3rd edition.
