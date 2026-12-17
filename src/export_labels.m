% export_labels.m
% The QT dataset stores the P/QRS/T labels as a MATLAB table inside each
% .mat file, which Python cannot read. This script writes each table out as a
% plain csv so that src/data.py can load it.
%
% Run it from the main project folder, after the dataset is in data/QTDataset/.
% It writes data/labels/ecg1_labels.csv ... ecg210_labels.csv

inDir  = fullfile('data', 'QTDataset');
outDir = fullfile('data', 'labels');
if ~exist(outDir, 'dir')
    mkdir(outDir);
end

for i = 1:210
    s = load(fullfile(inDir, sprintf('ecg%d.mat', i)), 'signalRegionLabels');
    writetable(s.signalRegionLabels, ...
        fullfile(outDir, sprintf('ecg%d_labels.csv', i)));
end

fprintf('Wrote 210 label files to %s\n', outDir);
