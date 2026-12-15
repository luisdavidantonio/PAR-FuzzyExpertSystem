%% inspect_fis.m
% One-click interactive inspection of StudentStressFES in MATLAB Desktop.
% Opens Fuzzy Logic Designer (variables, MFs, rules, rule inference and
% control surface views) and, when the release still ships them, the legacy
% Rule Viewer and Surface Viewer. Prints the four test students as input
% vectors ready to paste into the Rule Viewer / Rule Inference input box.
%
% Authors: Soham Chakraborty, Luis David Landicho Antonio

here = fileparts(mfilename("fullpath"));
if isempty(here)
    here = pwd;
end
fisFile = fullfile(here, "fis", "student_stress.fis");
if ~isfile(fisFile)
    run(fullfile(here, "build_fis.m"));
end
fis = readfis(fisFile);

students = [
    8.0   2.9  16.8  240.0  2.00    % Student 1 (CSV S014, low-stress baseline)
    4.0   7.6  53.9   30.0  9.00    % Student 2 (CSV S009, high-stress risk)
    6.0   7.0  39.0  112.5  6.25    % Student 3 (invented, every input at a crossover)
    7.2  11.4  46.0  200.0  3.50    % Student 4 (adapted from CSV S004, buffering)
    ];
fprintf("Input order: %s\n", strjoin(string({fis.Inputs.Name}), ", "));
for s = 1:size(students, 1)
    fprintf("Student %d: [%s]  ->  StressLevel = %.2f\n", s, ...
        strjoin(compose("%g", students(s, :)), " "), evalfis(fis, students(s, :)));
end

if usejava("desktop")
    fuzzyLogicDesigner(fisFile);
    try
        ruleview(fis);
        surfview(fis);
    catch err
        fprintf("Legacy viewers unavailable (%s).\nUse the Rule Inference and Control " + ...
            "Surface views inside Fuzzy Logic Designer instead.\n", err.message);
    end
else
    disp("No desktop detected: run this script from MATLAB Desktop to open the apps.");
end
