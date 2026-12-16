%% validate_and_test.m
% Validation, figure export and test cases for StudentStressFES
% (PAR Assignment 3, URV 2026-2027).
%
% Authors: Soham Chakraborty, Luis David Landicho Antonio
%
% Usage (current folder must be the repository root, the paths are relative):
%   matlab -batch "run('matlab/build_fis.m'); run('matlab/validate_and_test.m')"
%
% What it does
%   Check 1 (Task 1): fuzzy partition sum_i mu_i(x) = 1 for all 6 variables,
%                     membership function figure.
%   Check 2 (Task 2): exhaustive audit of the 3^5 = 243 label combinations
%                     (coverage, consistency, monotonicity), coverage map.
%   Check 3 (Task 3): FIS structure (plotfis), six 3D rule surfaces, and
%                     9^5 continuous grid monotonicity check.
%   Check 4 (Task 4): the four test students (fuzzified inputs, rule firing,
%                     centroid / bisector / mom / som / lom), what-if variants, and the
%                     500 dataset rows (full and neutral moderators), compared
%                     against matlab/expected/*.csv.
% Figures go to report/figures/task1..task4,
% numeric results and the console log go to matlab/results/.

here = fileparts(mfilename("fullpath"));
if isempty(here)
    here = pwd;
end
root = fileparts(here);
figRoot = fullfile(root, "report", "figures");
resDir = fullfile(here, "results");
expDir = fullfile(here, "expected");
fisFile = fullfile(here, "fis", "student_stress.fis");
outDirs = {fullfile(figRoot, "task1"), fullfile(figRoot, "task2"), fullfile(figRoot, "task3"), ...
    fullfile(figRoot, "task4"), resDir};
for k = 1:numel(outDirs)
    if ~isfolder(outDirs{k})
        mkdir(outDirs{k});
    end
end
if ~isfile(fisFile)
    run(fullfile(here, "build_fis.m"));
end
logFile = fullfile(resDir, "validation_log.txt");
if isfile(logFile)
    delete(logFile);
end
diary(logFile);
cleanupDiary = onCleanup(@() diary("off"));

fis = readfis(fisFile);
nIn = numel(fis.Inputs);
nR = numel(fis.Rules);
outVar = fis.Outputs(1);
yGrid = linspace(outVar.Range(1), outVar.Range(2), 101)';   % evalfis default NumSamplePoints
stressColors = [0.518 0.725 0.953; 0.145 0.490 0.878; 0.059 0.290 0.588];
labelColors = [0.145 0.490 0.878; 0.957 0.447 0.188; 0.000 0.722 0.580];
nFail = 0;
fprintf("FIS '%s': %d inputs, %d outputs, %d rules\n", fis.Name, nIn, numel(fis.Outputs), nR);
fprintf("And=%s Or=%s Imp=%s Agg=%s Defuzz=%s\n", fis.AndMethod, fis.OrMethod, ...
    fis.ImplicationMethod, fis.AggregationMethod, fis.DefuzzificationMethod);

%% Check 1 (Task 1): fuzzy partition and membership function plots
fprintf("\n== Check 1: fuzzy partition (1001-point grid) ==\n");
allVars = [fis.Inputs, fis.Outputs];
fig = newFigure(7.0, 6.2);
tl = tiledlayout(fig, 3, 2, "TileSpacing", "compact", "Padding", "compact");
for v = 1:numel(allVars)
    var = allVars(v);
    x = linspace(var.Range(1), var.Range(2), 1001);
    s = zeros(size(x));
    for j = 1:numel(var.MembershipFunctions)
        s = s + evalmf(var.MembershipFunctions(j), x);
    end
    err = max(abs(s - 1));
    ok = err < 1e-12;
    nFail = nFail + ~ok;
    fprintf("  %-17s max|sum mu - 1| = %.2e  %s\n", var.Name, err, passFail(ok));
    nexttile(tl);
    if v <= nIn
        plotmf(fis, "input", v);
    else
        plotmf(fis, "output", 1);
    end
    hold on
    plot(x, s, "--", "Color", [0.4 0.4 0.4], "LineWidth", 1);
    hold off
    mfNames = string({var.MembershipFunctions.Name});
    txts = findall(gca, "Type", "text");
    for t = 1:numel(txts)
        if ismember(string(txts(t).String), mfNames)
            txts(t).Position(2) = 1.06;
            txts(t).VerticalAlignment = "bottom";
        end
    end
    ylim([0 1.25]);
    title(var.Name + " [" + rangeText(var.Range) + "]", "FontWeight", "normal", "Interpreter", "none");
end
exportFigure(fig, fullfile(figRoot, "task1", "mf_all_variables.png"));
for v = 1:numel(allVars)
    var = allVars(v);
    x = linspace(var.Range(1), var.Range(2), 1001);
    s = zeros(size(x));
    for j = 1:numel(var.MembershipFunctions)
        s = s + evalmf(var.MembershipFunctions(j), x);
    end
    fSingle = newFigure(3.4, 2.05);
    set(groot, "CurrentFigure", fSingle);
    if v <= nIn
        plotmf(fis, "input", v);
    else
        plotmf(fis, "output", 1);
    end
    hold on
    plot(x, s, "--", "Color", [0.4 0.4 0.4], "LineWidth", 1);
    hold off
    mfNames = string({var.MembershipFunctions.Name});
    txts = findall(gca, "Type", "text");
    for t = 1:numel(txts)
        if ismember(string(txts(t).String), mfNames)
            txts(t).Position(2) = 1.06;
            txts(t).VerticalAlignment = "bottom";
        end
    end
    ylim([0 1.25]);
    ax = gca;
    ax.FontSize = 8;
    title(var.Name + " [" + rangeText(var.Range) + "]", "FontWeight", "normal", "Interpreter", "none");
    exportFigure(fSingle, fullfile(figRoot, "task1", "mf_" + var.Name + ".png"));
end

%% Check 2 (Task 2): coverage, consistency and monotonicity of the rule base
fprintf("\n== Check 2: rule base audit over all 3^5 label combinations ==\n");
ante = vertcat(fis.Rules.Antecedent);
cons = vertcat(fis.Rules.Consequent);
weights = [fis.Rules.Weight]';
conn = [fis.Rules.Connection]';
[g1, g2, g3, g4, g5] = ndgrid(1:3);
C = [g1(:) g2(:) g3(:) g4(:) g5(:)];          % row k = sub2ind([3 3 3 3 3], C(k,:))
match = false(size(C, 1), nR);
for r = 1:nR
    match(:, r) = all(ante(r, :) == 0 | C == ante(r, :), 2);
end
nMatch = sum(match, 2);
outClass = zeros(size(C, 1), 1);
nConflict = 0;
for k = 1:size(C, 1)
    o = unique(cons(match(k, :)));
    if numel(o) > 1
        nConflict = nConflict + 1;
    end
    if ~isempty(o)
        outClass(k) = o(1);
    end
end
riskStep = [-1 1 1 -1 1];   % shorter sleep, more screen/study, less activity, more pressure
nMono = 0;
for k = 1:size(C, 1)
    for i = 1:nIn
        c2 = C(k, :);
        c2(i) = c2(i) + riskStep(i);
        if c2(i) >= 1 && c2(i) <= 3
            k2 = sub2ind([3 3 3 3 3], c2(1), c2(2), c2(3), c2(4), c2(5));
            nMono = nMono + (outClass(k2) < outClass(k));
        end
    end
end
lens = sum(ante > 0, 2);
fprintf("  rules: %d (max 35), all conjunctive: %s\n", nR, passFail(all(conn == 1)));
fprintf("  premise lengths: 2 -> %d, 3 -> %d, 4 -> %d, 5 -> %d\n", sum(lens == 2), sum(lens == 3), ...
    sum(lens == 4), sum(lens == 5));
fprintf("  consequents: Low %d, Medium %d, High %d; weights: %s\n", sum(cons == 1), sum(cons == 2), ...
    sum(cons == 3), mat2str(unique(weights)'));
fprintf("  covered combinations: %d / %d  %s\n", nnz(nMatch > 0), size(C, 1), passFail(all(nMatch > 0)));
fprintf("  combinations matched by 1 rule: %d, by 2 rules: %d, by 3+: %d\n", sum(nMatch == 1), ...
    sum(nMatch == 2), sum(nMatch >= 3));
fprintf("  conflicting combinations (different consequents): %d  %s\n", nConflict, passFail(nConflict == 0));
fprintf("  monotonicity violations (more risk -> less stress): %d  %s\n", nMono, passFail(nMono == 0));
fprintf("  stress class of the 243 cells: Low %d, Medium %d, High %d\n", sum(outClass == 1), ...
    sum(outClass == 2), sum(outClass == 3));
nFail = nFail + ~all(nMatch > 0) + (nConflict > 0) + (nMono > 0) + (nR > 35) + ~all(conn == 1);
disp(showrule(fis));

% Coverage map: rows (Sleep, Screen, Activity), columns (Pressure, Study)
[rs, rt, ra] = ndgrid(1:3, 1:3, 1:3);
rowsSTA = sortrows([rs(:) rt(:) ra(:)]);
[cp, cl] = ndgrid(1:3, 1:3);
colsPL = sortrows([cp(:) cl(:)]);
M = zeros(size(rowsSTA, 1), size(colsPL, 1));
fig = newFigure(7.0, 7.7);
ax = axes(fig);
hold(ax, "on");
for i = 1:size(rowsSTA, 1)
    for j = 1:size(colsPL, 1)
        c = [rowsSTA(i, 1) rowsSTA(i, 2) colsPL(j, 2) rowsSTA(i, 3) colsPL(j, 1)];
        k = sub2ind([3 3 3 3 3], c(1), c(2), c(3), c(4), c(5));
        M(i, j) = outClass(k);
    end
end
imagesc(ax, M, [0.5 3.5]);
colormap(ax, stressColors);
for i = 1:size(rowsSTA, 1)
    for j = 1:size(colsPL, 1)
        c = [rowsSTA(i, 1) rowsSTA(i, 2) colsPL(j, 2) rowsSTA(i, 3) colsPL(j, 1)];
        k = sub2ind([3 3 3 3 3], c(1), c(2), c(3), c(4), c(5));
        txtColor = [1 1 1];
        if M(i, j) == 1
            txtColor = [0.1 0.1 0.1];
        end
        text(ax, j, i, strjoin(string(find(match(k, :))), ","), "HorizontalAlignment", "center", ...
            "FontSize", 6.5, "Color", txtColor);
    end
end
for b = 0.5:3:9.5
    xline(ax, b, "w", "LineWidth", 2);
end
for b = 0.5:3:27.5
    yline(ax, b, "w", "LineWidth", 1 + (mod(b - 0.5, 9) == 0));
end
ax.YDir = "reverse";
ax.XAxisLocation = "top";
ax.XLim = [0.5 9.5];
ax.YLim = [0.5 27.5];
ax.XTick = 1:9;
ax.YTick = 1:27;
ax.TickLength = [0 0];
ax.FontSize = 7;
ax.XTickLabel = compose("P %s / L %s", shortLabel(fis.Inputs(5), colsPL(:, 1)), ...
    shortLabel(fis.Inputs(3), colsPL(:, 2)));
ax.YTickLabel = compose("S %s | T %s | A %s", shortLabel(fis.Inputs(1), rowsSTA(:, 1)), ...
    shortLabel(fis.Inputs(2), rowsSTA(:, 2)), shortLabel(fis.Inputs(4), rowsSTA(:, 3)));
ax.XTickLabelRotation = 30;
hLeg = gobjects(1, 3);
outNames = string({outVar.MembershipFunctions.Name});
for c = 1:3
    hLeg(c) = patch(ax, NaN, NaN, stressColors(c, :), "EdgeColor", "none", ...
        "DisplayName", "Stress " + outNames(c));
end
legend(ax, hLeg, "Orientation", "horizontal", "Location", "southoutside", ...
    "Box", "off", "FontSize", 8);
hold(ax, "off");
title(ax, "Stress class per label combination (cell text = matching rule IDs)", ...
    "FontWeight", "normal", "FontSize", 8);
exportFigure(fig, fullfile(figRoot, "task2", "coverage_map.png"));

%% Check 3 (Task 3): structure and representative 3D rule surfaces
fprintf("\n== Check 3: structure and rule surfaces ==\n");
fig = newFigure(7.0, 3.0);
set(groot, "CurrentFigure", fig);
plotfis(fis);
if gcf ~= fig
    close(fig);   % plotfis opened its own figure
end
set(findall(gcf, "-property", "Interpreter"), "Interpreter", "none");   % keep the "_" in student_stress
exportFigure(gcf, fullfile(figRoot, "task3", "fis_structure.png"));

surfaces = {
    "surf_sleep_screen.png",               [1 2], [NaN NaN 34 150 5]
    "surf_pressure_study_modsleep.png",    [5 3], [6.5 3 NaN 225 NaN]
    "surf_pressure_study_longsleep.png",   [5 3], [8.5 3 NaN 225 NaN]
    "surf_screen_activity_shortsleep.png", [2 4], [5.0 NaN 34 NaN 5]
    "surf_screen_activity_longsleep.png",  [2 4], [8.5 NaN 34 NaN 5]
    "surf_sleep_pressure.png",             [1 5], [NaN 3 34 150 NaN]
    };
for k = 1:size(surfaces, 1)
    idx = surfaces{k, 2};
    ref = surfaces{k, 3};
    [X, Y, Z] = ruleSurface(fis, idx, ref, 31);
    fprintf("  %-38s z in [%.1f, %.1f]\n", surfaces{k, 1}, min(Z(:)), max(Z(:)));
    fig = newFigure(3.4, 2.9);
    ax = axes(fig);
    surf(ax, X, Y, Z, "EdgeAlpha", 0.3);   % light mesh: steep faces stay readable
    colormap(ax, parula);
    clim(ax, [0 100]);
    xlim(ax, fis.Inputs(idx(1)).Range);
    ylim(ax, fis.Inputs(idx(2)).Range);
    zlim(ax, [0 100]);
    xlabel(ax, fis.Inputs(idx(1)).Name);
    ylabel(ax, fis.Inputs(idx(2)).Name);
    zlabel(ax, outVar.Name);
    ax.FontSize = 7;
    view(ax, -37.5 + 60 * any(idx(1) == [2 5]), 30);
    exportFigure(fig, fullfile(figRoot, "task3", surfaces{k, 1}));
end

%% Check 3b (Task 3): continuous monotonicity over a 9^5 grid
fprintf("\n== Check 3b: continuous monotonicity (9^5 grid) ==\n");
g = cell(1, nIn);
for i = 1:nIn
    g{i} = linspace(fis.Inputs(i).Range(1), fis.Inputs(i).Range(2), 9);
end
[G1, G2, G3, G4, G5] = ndgrid(g{:});
Zgrid = reshape(evalfis(fis, [G1(:) G2(:) G3(:) G4(:) G5(:)]), [9 9 9 9 9]);
totalSteps = 0;
nDips = 0;
maxDip = 0;
for i = 1:nIn
    d = diff(Zgrid, 1, i);
    if riskStep(i) < 0
        d = -d;
    end
    totalSteps = totalSteps + numel(d);
    neg = d < -1e-9;
    nDips = nDips + nnz(neg);
    if any(neg(:))
        maxDip = max(maxDip, max(-d(neg)));
    end
end
okMonoGrid = maxDip < 3.0;
nFail = nFail + ~okMonoGrid;
fprintf("  9^5 grid steps: %d, dips: %d (%.1f%%), max dip: %.2f  %s\n", ...
    totalSteps, nDips, 100 * nDips / totalSteps, maxDip, passFail(okMonoGrid));

%% Check 4 (Task 4): four test students and the 500 dataset rows
fprintf("\n== Check 4: test students vs expected values ==\n");
S = readtable(fullfile(expDir, "expected_students.csv"), "TextType", "string");
F = readtable(fullfile(expDir, "expected_rule_firing.csv"), "TextType", "string");
inNames = ["sleep" "screen" "study" "activity" "pressure"];
studentRows = strings(height(S), 1);
firingRows = strings(0, 1);
weightConvention = "";
for s = 1:height(S)
    x = S{s, inNames};
    [out, ~, ruleOut, aggOut, ruleFiring] = evalfis(fis, x);
    bis = defuzz(yGrid, aggOut, "bisector");
    mom = defuzz(yGrid, aggOut, "mom");
    som = defuzz(yGrid, aggOut, "som");
    lom = defuzz(yGrid, aggOut, "lom");
    mu = fuzzifyAll(fis, x);
    anteDeg = ones(nR, 1);
    for r = 1:nR
        for i = 1:nIn
            if ante(r, i) > 0
                anteDeg(r) = min(anteDeg(r), mu{i}(ante(r, i)));
            end
        end
    end
    weighted = weights .* anteDeg;
    if max(abs(ruleFiring(:) - weighted)) < 1e-9
        weightConvention = "ruleFiring = weight * min(memberships)";
    elseif max(abs(ruleFiring(:) - anteDeg)) < 1e-9
        weightConvention = "ruleFiring = min(memberships), weight applied at implication";
    end
    expF = F(F.student == S.student(s), :);
    errFiring = max(abs(weighted - expF.firing));
    errAnte = max(abs(anteDeg - expF.antecedent));
    okC = abs(out - S.centroid(s)) < 1e-6;
    okB = abs(bis - S.bisector(s)) < 1e-6;
    okM = abs(mom - S.mom(s)) < 1e-6;
    okS = abs(som - S.som(s)) < 1e-6;
    okL = abs(lom - S.lom(s)) < 1e-6;
    okF = errFiring < 1e-9 && errAnte < 1e-9;
    lab = stressLabel(outVar, out);
    nFail = nFail + ~okC + ~okS + ~okL + ~okF + (lab ~= S.label(s));
    fprintf("\n  Student %d: input %s\n", S.student(s), mat2str(x));
    for i = 1:nIn
        names = string({fis.Inputs(i).MembershipFunctions.Name});
        nz = find(mu{i} > 0);
        parts = strings(1, numel(nz));
        for k = 1:numel(nz)
            parts(k) = sprintf("%s=%.4g", names(nz(k)), mu{i}(nz(k)));
        end
        fprintf("    %-17s %s\n", fis.Inputs(i).Name, strjoin(parts, ", "));
    end
    act = find(weighted > 0);
    for r = act'
        fprintf("    R%-2d antecedent %.4f x weight %.2f = %.4f -> %s\n", r, anteDeg(r), weights(r), ...
            weighted(r), outVar.MembershipFunctions(cons(r)).Name);
        firingRows(end + 1, 1) = sprintf("%d,%d,%.10f,%.2f,%.10f", S.student(s), r, anteDeg(r), ...
            weights(r), weighted(r)); %#ok<SAGROW>
    end
    fprintf("    centroid %.4f (expected %.4f) %s | bisector %.2f %s | mom %.2f %s | som %.0f %s | lom %.0f %s | label %s\n", ...
        out, S.centroid(s), passFail(okC), bis, passFail(okB, "WARN"), mom, passFail(okM, "WARN"), ...
        som, passFail(okS), lom, passFail(okL), lab);
    fprintf("    firing strengths and memberships vs expected: %s\n", passFail(okF));
    studentRows(s) = sprintf("%d,%.10f,%.10f,%.10f,%.10f,%.10f,%s", S.student(s), out, bis, mom, som, lom, lab);
    studentFigure(fis, x, mu, weighted, cons, ruleOut, aggOut, yGrid, [out bis mom], ...
        stressColors, labelColors, fullfile(figRoot, "task4", sprintf("student%d_inference.png", S.student(s))));
end
fprintf("\n  MATLAB convention detected: %s\n", weightConvention);
writelines(["student,centroid,bisector,mom,som,lom,label"; studentRows], fullfile(resDir, "students_matlab.csv"));
writelines(["student,rule,antecedent,weight,firing"; firingRows], fullfile(resDir, "rule_firing_matlab.csv"));

fprintf("\n== Check 4b: what-if variants used in the discussion ==\n");
W = readtable(fullfile(expDir, "expected_whatif.csv"), "TextType", "string");
outW = evalfis(fis, W{:, inNames});
for k = 1:height(W)
    labW = stressLabel(outVar, outW(k));
    okW = abs(outW(k) - W.centroid(k)) < 1e-6 && labW == W.label(k);
    nFail = nFail + ~okW;
    fprintf("  variant %-3s %s -> %.4f %s (expected %.4f %s) %s\n", W.variant(k), mat2str(W{k, inNames}), ...
        outW(k), labW, W.centroid(k), W.label(k), passFail(okW));
end

fprintf("\n== Check 4c: 500 dataset students (PA No/Yes -> 75/225 min, AP Low/Medium/High -> 2/5/8) ==\n");
D = readtable(fullfile(expDir, "expected_dataset.csv"), "TextType", "string");
outD = evalfis(fis, D{:, inNames});
errD = max(abs(outD - D.centroid));
labD = strings(height(D), 1);
for k = 1:height(D)
    labD(k) = stressLabel(outVar, outD(k));
end
okD = errD < 1e-6 && all(labD == D.label);
nFail = nFail + ~okD;
fprintf("  max |centroid - expected| = %.2e  %s\n", errD, passFail(okD));
classes = ["Low" "Medium" "High"];
fprintf("  agreement with dataset labels: %d / %d\n", sum(labD == D.csv_label), height(D));
fprintf("  confusion (rows = dataset label, cols = FIS label):\n");
for a = classes
    fprintf("    %-7s %4d %4d %4d\n", a, sum(D.csv_label == a & labD == classes(1)), ...
        sum(D.csv_label == a & labD == classes(2)), sum(D.csv_label == a & labD == classes(3)));
end
writetable(table(D.student_id, D.csv_label, outD, labD, 'VariableNames', ...
    ["student_id" "csv_label" "centroid" "label"]), fullfile(resDir, "dataset_matlab.csv"));

Xneut = D{:, inNames};
Xneut(:, 4) = 150;
Xneut(:, 5) = 5;
outN = evalfis(fis, Xneut);
labN = strings(height(D), 1);
for k = 1:height(D)
    labN(k) = stressLabel(outVar, outN(k));
end
agreeN = sum(labN == D.csv_label);
okN = agreeN == 485;
nFail = nFail + ~okN;
fprintf("  moderators neutral (PA=150, AP=5) agreement: %d / %d  %s\n", ...
    agreeN, height(D), passFail(okN));
fprintf("  neutral confusion (rows = dataset label, cols = FIS label):\n");
for a = classes
    fprintf("    %-7s %4d %4d %4d\n", a, sum(D.csv_label == a & labN == classes(1)), ...
        sum(D.csv_label == a & labN == classes(2)), sum(D.csv_label == a & labN == classes(3)));
end

fprintf("\n== Summary: %d failed check(s) ==\n", nFail);
clear cleanupDiary;
if nFail > 0
    error("validate_and_test:failed", "%d check(s) failed, see %s", nFail, logFile);
end

%% =====================================================================
function fig = newFigure(w, h)
fig = figure("Visible", "off", "Units", "inches", "Position", [1 1 w h], "Color", "w");
useLightTheme(fig);
end

function useLightTheme(fig)
% The figures go into a report printed on white paper, so they use the
% light theme even when MATLAB runs with a dark desktop theme (R2025a+).
try
    theme(fig, "light");
catch
    try
        fig.Theme = "light";
    catch
        % release without figure themes: figures are already light
    end
end
end

function exportFigure(fig, file)
useLightTheme(fig);
exportgraphics(fig, file, "Resolution", 200);
close(fig);
fprintf("  exported %s\n", file);
end

function t = passFail(ok, failWord)
if nargin < 2
    failWord = "FAIL";
end
if ok
    t = "PASS";
else
    t = failWord;
end
end

function t = rangeText(r)
t = sprintf("%g, %g", r(1), r(2));
end

function s = shortLabel(var, idx)
names = string({var.MembershipFunctions.Name});
names(names == "Moderate") = "Mod";
s = names(idx);
s = s(:);
end

function mu = fuzzifyAll(fis, x)
mu = cell(1, numel(fis.Inputs));
for i = 1:numel(fis.Inputs)
    mfs = fis.Inputs(i).MembershipFunctions;
    mu{i} = zeros(1, numel(mfs));
    for j = 1:numel(mfs)
        mu{i}(j) = evalmf(mfs(j), x(i));
    end
end
end

function lab = stressLabel(outVar, value)
% Label with the largest output membership at the crisp value (ties -> Medium).
m = zeros(1, numel(outVar.MembershipFunctions));
for j = 1:numel(m)
    m(j) = evalmf(outVar.MembershipFunctions(j), value);
end
names = string({outVar.MembershipFunctions.Name});
best = find(abs(m - max(m)) < 1e-12);
if numel(best) > 1
    lab = "Medium";
else
    lab = names(best);
end
end

function [X, Y, Z] = ruleSurface(fis, idx, ref, n)
% gensurf with explicit reference values; falls back to a manual evalfis grid.
try
    opt = gensurfOptions("InputIndex", idx, "OutputIndex", 1, "NumGridPoints", [n n], ...
        "ReferenceInputs", ref);
    [X, Y, Z] = gensurf(fis, opt);
catch err
    fprintf("  gensurf unavailable (%s), using evalfis grid\n", err.message);
    xs = linspace(fis.Inputs(idx(1)).Range(1), fis.Inputs(idx(1)).Range(2), n);
    ys = linspace(fis.Inputs(idx(2)).Range(1), fis.Inputs(idx(2)).Range(2), n);
    [X, Y] = meshgrid(xs, ys);
    P = repmat(ref, numel(X), 1);
    P(:, idx(1)) = X(:);
    P(:, idx(2)) = Y(:);
    Z = reshape(evalfis(fis, P), size(X));
end
end

function studentFigure(fis, x, mu, firing, cons, ruleOut, aggOut, y, crisp, stressColors, labelColors, file)
fig = newFigure(7.0, 4.4);
tl = tiledlayout(fig, 2, 6, "TileSpacing", "compact", "Padding", "compact");
short = ["Sleep" "Screen" "Study" "Activity" "Pressure"];   % full names overlap in narrow tiles
for i = 1:numel(fis.Inputs)
    ax = nexttile(tl, i);
    xs = linspace(fis.Inputs(i).Range(1), fis.Inputs(i).Range(2), 501);
    hold(ax, "on");
    for j = 1:numel(fis.Inputs(i).MembershipFunctions)
        plot(ax, xs, evalmf(fis.Inputs(i).MembershipFunctions(j), xs), "Color", labelColors(j, :), ...
            "LineWidth", 1.4);
        if mu{i}(j) > 0
            plot(ax, x(i), mu{i}(j), "o", "MarkerFaceColor", labelColors(j, :), ...
                "MarkerEdgeColor", "w", "MarkerSize", 5);
        end
    end
    xline(ax, x(i), "Color", [0.925 0.275 0.278], "LineWidth", 1.1);
    hold(ax, "off");
    ylim(ax, [0 1.08]);
    xlim(ax, fis.Inputs(i).Range);
    ax.FontSize = 6;
    xlabel(ax, sprintf("%s = %g", short(i), x(i)), "FontSize", 6.5, "Interpreter", "none");
end
ax = nexttile(tl, 6);
axis(ax, "off");
text(ax, 0, 0.5, ["blue: label 1"; "orange: label 2"; "green: label 3"; "red: crisp input"], ...
    "FontSize", 6.5, "VerticalAlignment", "middle");

ax = nexttile(tl, 7, [1 2]);
act = find(firing > 0);
hold(ax, "on");
for k = 1:numel(act)
    barh(ax, k, firing(act(k)), 0.6, "FaceColor", stressColors(cons(act(k)), :), "EdgeColor", "none");
    text(ax, firing(act(k)) + 0.02, k, sprintf("%.3f", firing(act(k))), "FontSize", 6.5);
end
hold(ax, "off");
ax.YDir = "reverse";
ax.YTick = 1:numel(act);
ax.YTickLabel = compose("R%d", act);
ax.FontSize = 7;
xlim(ax, [0 1.18]);   % room for the value label of a bar at 1
ax.XTick = 0:0.2:1;
ylim(ax, [0.4 numel(act) + 0.6]);
xlabel(ax, "firing strength (weight x min)");

ax = nexttile(tl, 9, [1 4]);
hold(ax, "on");
outVar = fis.Outputs(1);
names = string({outVar.MembershipFunctions.Name});
for c = 1:3
    rows = find(cons == c & firing > 0);
    if ~isempty(rows)
        area(ax, y, max(ruleOut(:, rows), [], 2), "FaceColor", stressColors(c, :), "FaceAlpha", 0.6, ...
            "EdgeColor", "none", "DisplayName", names(c) + " (clipped)");
    end
    plot(ax, y, evalmf(outVar.MembershipFunctions(c), y), ":", "Color", stressColors(c, :), ...
        "HandleVisibility", "off");
end
plot(ax, y, aggOut, "k", "LineWidth", 1.4, "DisplayName", "aggregated (max)");
styles = ["-" "--" ":"];
tags = ["centroid" "bisector" "mom"];
for k = 1:3
    xline(ax, crisp(k), styles(k), "Color", [0.925 0.275 0.278], "LineWidth", 1.2, ...
        "DisplayName", sprintf("%s %.2f", tags(k), crisp(k)));
end
hold(ax, "off");
xlim(ax, outVar.Range);
ylim(ax, [0 1.15]);
ax.FontSize = 7;
xlabel(ax, outVar.Name);
legend(ax, "Location", "eastoutside", "FontSize", 6, "Box", "off");
exportFigure(fig, file);
end
