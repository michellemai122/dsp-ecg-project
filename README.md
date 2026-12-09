## Project overview

This project finds heartbeats in ECG signals and works out heart rate in beats per minute (BPM). We then add three kinds of noise to the signal (baseline wander, powerline hum, and muscle noise), clean it with FIR and IIR filters, and check how much the noise changes the BPM we measure.

The main result is that baseline wander and powerline noise never break the heartbeat detector, but muscle noise does once it gets strong. Filters raise the signal quality a lot, but they barely help the BPM in that case. We also found that a causal IIR filter can make the signal worse because it delays different frequencies by different amounts.

## Dataset

We use the QT ECG dataset from MathWorks, which is built from the PhysioNet QT Database. Download it here: https://www.mathworks.com/supportfiles/SPT/data/QTDatabaseECGData.zip. The original source is https://www.physionet.org/physiobank/database/qtdb/.

It has 105 patients with 2 channels each, so 210 files named ecg1.mat to ecg210.mat. Each file is about 15 minutes of ECG sampled at 250 Hz, with automatic labels for the P, QRS and T waves. The labels were made by an algorithm, not checked by a person.

The data is not in this repo, so you need to download it yourself and unzip it into the data/ folder. The zip already contains a QTDataset/ folder, so you should end up with the 210 .mat files in data/QTDataset/.

## Setup

You need Python 3 and MATLAB. Python reads the signals, but the labels are saved in a MATLAB table that Python cannot open, so MATLAB is used once to turn them into CSV files.

First install the Python packages. On Mac or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, use `python` instead of `python3`, and activate with `.venv\Scripts\activate` in PowerShell or `source .venv/Scripts/activate` in Git Bash. When installing Python from python.org, tick "Add python.exe to PATH".

Then open a terminal in the data folder and run this once. It creates data/labels/ with one CSV per record. On a Mac with an Apple chip, put arch -x86_64 in front of the MATLAB path.

```
matlab -batch "if ~exist('labels','dir'), mkdir('labels'); end; f=dir('QTDataset/ecg*.mat'); for i=1:numel(f), s=load(fullfile('QTDataset',f(i).name),'signalRegionLabels'); writetable(s.signalRegionLabels, fullfile('labels',[erase(f(i).name,'.mat') '_labels.csv'])); end; disp(numel(f))"
```

It should print 210 when it finishes.

If you don't have MATLAB installed, you can use MATLAB Online (free with a Columbia account) instead. Upload the zip, then run these lines one at a time in the Command Window. They unzip into a temporary folder, because loading the files straight from MATLAB Drive can fail:

```
src = fullfile(tempdir,'qt'); unzip('QTDatabaseECGData.zip', src);
if ~exist('labels','dir'), mkdir('labels'); end; f=dir(fullfile(src,'QTDataset','ecg*.mat')); for i=1:numel(f), s=load(fullfile(f(i).folder,f(i).name),'signalRegionLabels'); writetable(s.signalRegionLabels, fullfile('labels',[erase(f(i).name,'.mat') '_labels.csv'])); end; disp(numel(f))
zip('labels.zip','labels');
```

Download labels.zip and unzip it into data/, so the CSV files end up in data/labels/.

## How to run

Run these from the main project folder, with the virtual environment turned on.

```
python src/experiment.py
```

This runs the full experiment on 21 patients and takes about a minute. It saves the results table to results/summary.csv. The figures are made by these scripts, and each one saves a picture in figures/:

```
python src/check_spectra.py
python src/fig_filter_responses.py
python src/fig_experiment_results.py
python src/fig_before_after.py
```

## Folder guide

src/ has all the code: noise.py adds the noise, filters.py has the FIR and IIR filters, detect.py finds the beats and computes BPM, scoring.py measures SNR and BPM error, and experiment.py runs everything together. figures/ has the pictures for the report. results/ has the results table. data/ is where you put the dataset and the label CSVs.

## Team and roles

- Michelle H. Mai: [what they did]
- Sunny Hu: [what they did]
- Navkarn Singh Daroch: [what they did]
- Miriam C. Trujillo: [what they did]

## Results

We tested noise from 10 dB down to -20 dB SNR on 21 patients, split into 10 second windows. A window counts as a failure if the BPM is more than 5 off. Even on clean ECG about 1% of windows fail, so that is the baseline.

Baseline wander and powerline noise stayed at that baseline at every level, because the detector's own 5 to 15 Hz band-pass already removes them. Muscle noise was the only one that broke it: about 5% of windows failed at -10 dB and about 53% at -20 dB. The muscle filters raised the SNR by around 10 dB but barely changed the BPM, because muscle noise overlaps the frequencies of the heartbeat.

FIR filters keep the shape of the heartbeat but delay the signal by a fixed amount. IIR filters are sharper but delay each frequency differently. The causal IIR filter gave the lowest SNR improvement for baseline wander and muscle noise, and at high input SNR it even made the signal worse. For powerline noise, the narrow IIR notch did better than the FIR filter. Full numbers are in results/summary.csv.

## References

- The MathWorks, Inc., "Data sets for signal processing," Signal Processing Toolbox documentation. https://www.mathworks.com/help/signal/ug/data-sets-for-signal-processing.html
- P. Laguna, R. G. Mark, A. L. Goldberger, and G. B. Moody, "A database for evaluation of algorithms for measurement of QT and other waveform intervals in the ECG," Computers in Cardiology, vol. 24, 1997.
- A. L. Goldberger et al., "PhysioBank, PhysioToolkit, and PhysioNet," Circulation, vol. 101, no. 23, 2000.
- J. Pan and W. J. Tompkins, "A real-time QRS detection algorithm," IEEE Trans. Biomed. Eng., vol. BME-32, no. 3, 1985.
- Oppenheim and Schafer, Discrete-Time Signal Processing, 3rd edition.
