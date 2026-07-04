%% Multi-Agent Fan-Out Protocol (MAFP) Numerical Simulation
% This script reproduces paper-ready numerical comparisons for:
% star, mesh, random complex group communication, and MAFP.

clear; clc; close all;
rng(11);

%% Agent matrix
% Columns:
% authority, trust, cost, latency, can_delegate, fit_to_task
agentNames = ["coordinator","math","protocol","security","builder","evaluator","writer"];
A = [
    0.95 0.86 0.10 0.10 1 0.22;
    0.82 0.90 0.10 0.10 1 0.34;
    0.80 0.88 0.10 0.10 1 0.53;
    0.90 0.92 0.10 0.10 1 0.31;
    0.74 0.84 0.10 0.10 1 0.28;
    0.78 0.87 0.10 0.10 1 0.30;
    0.62 0.80 0.10 0.10 0 0.12
];

risk = 0.55;
maxFanout = 3;
modes = ["star","mesh","random_group","mafp","mafp_cdg"];

%% Equations
% Utility:
% U_j = 0.42*fit_j + 0.22*trust_j + 0.14*authority_j
%       - 0.05*cost_j - 0.04*latency_j - 0.18*risk*(1-trust_j)
%
% Delegation probability:
% P_D(j,d) = 1 / (1 + exp(-z_D))
% z_D = -0.20 + 1.15*(1-fit_j) + 0.55*risk + 0.25*authority_j - 0.38*d
%
% Response probability:
% P_R(j) = 1 / (1 + exp(-z_R))
% z_R = -0.05 + 1.70*fit_j + 0.42*trust_j - 0.35*risk
%
% Counterfactual Delegation Gate:
% CDG_j = E[value | delegate] - E[value | direct_answer] - E[cost + latency + risk]
% delegate only if CDG_j > 0

authority = A(:,1);
trust = A(:,2);
cost = A(:,3);
baseLatency = A(:,4);
canDelegate = A(:,5);
fit = A(:,6);

U = 0.42*fit + 0.22*trust + 0.14*authority - 0.05*cost - 0.04*baseLatency - 0.18*risk.*(1-trust);
P_R = sigmoid(-0.05 + 1.70*fit + 0.42*trust - 0.35*risk);

results = table('Size',[numel(modes),9], ...
    'VariableTypes',["string","double","double","double","double","double","double","double","double"], ...
    'VariableNames',["mode","calls","coverage","expectedDelegations","delegationPercent","responsePercent","latency","quality","score"]);

delegationTotals = zeros(numel(modes),1);

for m = 1:numel(modes)
    mode = modes(m);
    [src,tgt,depth] = buildEdges(mode, U, maxFanout);
    nCalls = numel(tgt);
    if nCalls == 0
        nCalls = 1;
    end

    P_D = canDelegate(tgt) .* sigmoid(-0.20 + 1.15*(1-fit(tgt)) + 0.55*risk + 0.25*authority(tgt) - 0.38*depth);
    if mode == "mafp_cdg"
        cdg = computeCDG(tgt, fit, trust, authority, cost, risk, depth, canDelegate);
        P_D(cdg <= 0) = 0;
    end
    lat = baseLatency(tgt) .* (1 + 0.22*depth) + 0.05*P_D;
    expectedDelegations = sum(P_D);
    expectedResponses = sum(P_R(tgt));
    coverage = min(1.0, numel(unique(tgt)) / (numel(agentNames)-1));
    riskExposure = risk * sum(1 - trust(tgt));

    if mode == "star" || mode == "mafp"
        wallLatency = max(lat);
    else
        wallLatency = sum(lat);
    end

    quality = min(1.0, 0.45*coverage + 0.35*(expectedResponses/nCalls) + 0.20*min(1.0, expectedDelegations/numel(agentNames)));
    score = max(0.0, quality - 0.035*sum(lat) - 0.028*riskExposure - 0.018*numel(tgt));

    results(m,:) = {mode, numel(tgt), coverage, expectedDelegations, 100*expectedDelegations/nCalls, 100*expectedResponses/nCalls, wallLatency, quality, score};
    delegationTotals(m) = expectedDelegations;
end

disp(results);

%% PDF/CDF of delegation share by communication mode
delegationPdf = delegationTotals ./ sum(delegationTotals);
delegationCdf = cumsum(delegationPdf);

distTable = table(modes', delegationPdf, delegationCdf, ...
    'VariableNames', ["mode","delegationPDF","delegationCDF"]);
disp(distTable);

%% Figures
figure('Name','MAFP KPI Comparison');
tiledlayout(2,2);

nexttile;
bar(categorical(results.mode), results.score);
title('Overall Score'); ylabel('score'); grid on;

nexttile;
bar(categorical(results.mode), results.quality);
title('Expected Quality'); ylabel('quality'); grid on;

nexttile;
bar(categorical(results.mode), results.latency);
title('Wall Latency'); ylabel('latency units'); grid on;

nexttile;
bar(categorical(results.mode), results.delegationPercent);
title('Delegation Percentage'); ylabel('%'); grid on;

figure('Name','Delegation PDF/CDF');
plot(categorical(modes), delegationPdf, '-o', 'LineWidth', 1.8); hold on;
plot(categorical(modes), delegationCdf, '-s', 'LineWidth', 1.8);
legend('PDF','CDF', 'Location','best');
title('Delegation Distribution Across Communication Modes');
ylabel('probability'); grid on;

%% Local functions
function y = sigmoid(x)
    y = 1 ./ (1 + exp(-x));
end

function [src,tgt,depth] = buildEdges(mode, U, maxFanout)
    n = numel(U);
    coordinator = 1;
    switch mode
        case "star"
            [~,ranked] = sort(U, 'descend');
            ranked(ranked == coordinator) = [];
            tgt = ranked(1:maxFanout);
            src = coordinator * ones(size(tgt));
            depth = zeros(size(tgt));
        case "mesh"
            src = [];
            tgt = [];
            depth = [];
            threshold = 0.30;
            for i = 1:n
                for j = 1:n
                    if i ~= j && U(j) >= threshold
                        src(end+1,1) = i; %#ok<AGROW>
                        tgt(end+1,1) = j; %#ok<AGROW>
                        depth(end+1,1) = 1; %#ok<AGROW>
                    end
                end
            end
        case "random_group"
            src = [];
            tgt = [];
            depth = [];
            for i = 1:n
                candidates = setdiff(1:n, i);
                candidates = candidates(randperm(numel(candidates)));
                k = randi([1, min(maxFanout, numel(candidates))]);
                selected = candidates(1:k);
                src = [src; i * ones(k,1)]; %#ok<AGROW>
                tgt = [tgt; selected(:)]; %#ok<AGROW>
                depth = [depth; randi([0,2], k, 1)]; %#ok<AGROW>
            end
        case {"mafp","mafp_cdg"}
            [~,ranked] = sort(U, 'descend');
            ranked(ranked == coordinator) = [];
            first = ranked(1:maxFanout);
            src = coordinator * ones(numel(first),1);
            tgt = first(:);
            depth = zeros(numel(first),1);
            for j = first(:)'
                next = ranked(ranked ~= j);
                fan = next(1:min(maxFanout, numel(next)));
                src = [src; j * ones(numel(fan),1)]; %#ok<AGROW>
                tgt = [tgt; fan(:)]; %#ok<AGROW>
                depth = [depth; ones(numel(fan),1)]; %#ok<AGROW>
            end
        otherwise
            error('Unknown mode');
    end
end

function cdg = computeCDG(tgt, fit, trust, authority, cost, risk, depth, canDelegate)
    directResponse = sigmoid(-0.05 + 1.70*fit(tgt) + 0.42*trust(tgt) - 0.35*risk);
    delegatedResponse = mean(directResponse);
    coverageGain = min(1.0, 0.35 + 0.10*numel(unique(tgt)));
    delegatedCost = cost(tgt);
    delegatedRisk = risk .* (1 - trust(tgt));
    cdg = canDelegate(tgt) .* (0.48*delegatedResponse + 0.32*coverageGain - 0.70*directResponse - 0.08*delegatedCost - 0.08*delegatedRisk - 0.04*depth);
end
