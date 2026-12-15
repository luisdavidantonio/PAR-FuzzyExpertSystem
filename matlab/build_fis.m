%% build_fis.m
% Builds the Mamdani fuzzy expert system "StudentStressFES" for PAR
% Assignment 3 (URV, 2026-2027) and writes it to fis/student_stress.fis.
%
% Authors: Soham Chakraborty, Luis David Landicho Antonio
% Tested target: MATLAB R2026b + Fuzzy Logic Toolbox (uses only the
% object API available since R2018b: mamfis, addInput, addMF, addRule,
% writeFIS).
%
% Usage (from the repository root or from matlab/):
%   matlab -batch "run('matlab/build_fis.m')"
%
% Membership functions are written in the (a,b,c,d) notation of the brief.
% A triangle (a,b,b,d) is stored as trimf([a b d]); a trapezoid (a,b,c,d)
% as trapmf([a b c d]). Every variable is a strong (Ruspini) fuzzy
% partition: the memberships of its three labels add up to 1 everywhere.

here = fileparts(mfilename("fullpath"));
if isempty(here)
    here = pwd;
end

%% 1. Inference engine (Task 3): Mamdani, min t-norm, max t-conorm
fis = mamfis( ...
    "Name", "StudentStressFES", ...
    "AndMethod", "min", ...            % t-norm for conjunctive premises
    "OrMethod", "max", ...             % t-conorm (unused: AND-only rules)
    "ImplicationMethod", "min", ...    % clip each consequent at its firing strength
    "AggregationMethod", "max", ...    % union of the clipped consequents
    "DefuzzificationMethod", "centroid");

%% 2. Linguistic variables (Task 1)
% Each row: {name, range, {label, (a,b,c,d)} x 3}
vars = {
    "SleepDuration",    [4 9],    {"Short",    [4.0 4.0 5.5 6.5]; ...
                                   "Moderate", [5.5 6.5 6.5 7.5]; ...
                                   "Long",     [6.5 7.5 9.0 9.0]}
    "ScreenTime",       [2 12],   {"Low",      [2 2 4 6]; ...
                                   "Moderate", [4 6 6 8]; ...
                                   "High",     [6 8 12 12]}
    "StudyLoad",        [14 56],  {"Light",    [14 14 24 34]; ...
                                   "Moderate", [24 34 34 44]; ...
                                   "Heavy",    [34 44 56 56]}
    "PhysicalActivity", [0 300],  {"Low",      [0 0 75 150]; ...
                                   "Moderate", [75 150 150 225]; ...
                                   "High",     [150 225 300 300]}
    "AcademicPressure", [0 10],   {"Low",      [0 0 2.5 5]; ...
                                   "Moderate", [2.5 5 5 7.5]; ...
                                   "High",     [5 7.5 10 10]}
    };
outVar = {"StressLevel", [0 100], {"Low",    [0 0 25 50]; ...
                                   "Medium", [25 50 50 75]; ...
                                   "High",   [50 75 100 100]}};

for i = 1:size(vars, 1)
    fis = addInput(fis, vars{i, 2}, "Name", vars{i, 1});
    fis = addLabels(fis, vars{i, 1}, vars{i, 3});
end
fis = addOutput(fis, outVar{2}, "Name", outVar{1});
fis = addLabels(fis, outVar{1}, outVar{3});

%% 4. Save the inspectable FIS file
fisDir = fullfile(here, "fis");
if ~isfolder(fisDir)
    mkdir(fisDir);
end
fisFile = fullfile(fisDir, "student_stress.fis");
writeFIS(fis, fisFile);
fprintf("Wrote %s (%d inputs, %d rules)\n", fisFile, numel(fis.Inputs), numel(fis.Rules));

%% =====================================================================
function fis = addLabels(fis, varName, labels)
% Adds three labels given in (a,b,c,d) notation; triangles have b == c.
for j = 1:size(labels, 1)
    p = labels{j, 2};
    if p(2) == p(3)
        fis = addMF(fis, varName, "trimf", p([1 2 4]), "Name", labels{j, 1});
    else
        fis = addMF(fis, varName, "trapmf", p, "Name", labels{j, 1});
    end
end
end
