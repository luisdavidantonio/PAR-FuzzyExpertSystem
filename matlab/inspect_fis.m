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

expFile = fullfile(here, "expected", "expected_students.csv");
if ~isfile(expFile)
    error("inspect_fis:missingExpected", "Expected students file not found at %s.", expFile);
end
S = readtable(expFile, "TextType", "string");
inNames = ["sleep" "screen" "study" "activity" "pressure"];
students = S{:, inNames};
fprintf("Input order: %s\n", strjoin(string({fis.Inputs.Name}), ", "));
for s = 1:size(students, 1)
    fprintf("Student %d: [%s]  ->  StressLevel = %.2f\n", S.student(s), ...
        strjoin(compose("%g", students(s, :)), " "), evalfis(fis, students(s, :)));
end

if usejava("desktop")
    fuzzyLogicDesigner(fisFile);
    try
        ruleview(fis);
    catch err
        fprintf("ruleview is unavailable (%s). Use Rule Inference inside Fuzzy Logic Designer.\n", err.message);
    end
    try
        surfview(fis);
    catch err
        fprintf("surfview is unavailable (%s). Use Control Surface inside Fuzzy Logic Designer.\n", err.message);
    end
else
    disp("No desktop detected: run this script from MATLAB Desktop to open the apps.");
end
