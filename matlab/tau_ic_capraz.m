% 48 capraz dogrulama: grup ici tau2 ile basamak (S, c, tau2_c, permutasyon p) ve BL ON/OFF asama-2 (z, p, red).
% Python'dan bagimsiz yazildi. Girdi: data/matlab_tau_ic/ (araclar/tau_ic_matlab_icin.py) ve data/matlab_bl/ (Y, SE,
% python_z_p_r_ic.csv; py -I gercek/bl_cadence.py ic). Calistirma: addpath(fullfile(pwd,'matlab')); tau_ic_capraz
function tau_ic_capraz()
D = fullfile(pwd, 'data', 'matlab_tau_ic');
PY = csvread(fullfile(D, 'python.csv'));
f1 = 0;
for i = 0:4
    A = csvread(fullfile(D, sprintf('seri%d.csv', i))); y = A(:, 1)'; s = A(:, 2)';
    I = csvread(fullfile(D, sprintf('perm%d.csv', i)));
    [S, c, t2] = basamak_ic(y, s);
    Sp = zeros(999, 1);
    for k = 1:999, Sp(k) = basamak_ic(y(I(k, :)), s(I(k, :))); end
    p = (1 + sum(Sp >= S - 1e-12)) / 1000;
    f1 = max([f1, abs(S - PY(i+1, 1)) / max(1, S), abs(c - PY(i+1, 2)), abs(t2 - PY(i+1, 3)), abs(p - PY(i+1, 4))]);
end
fprintf('basamak: en buyuk fark %.3g\n', f1);
% BL asama 2
B = fullfile(pwd, 'data', 'matlab_bl');
Y = csvread(fullfile(B, 'Y.csv')); SE = max(csvread(fullfile(B, 'SE.csv')), 1e-6);
P2 = csvread(fullfile(B, 'python_z_p_r_ic.csv'));
n = size(Y, 1);
C = nchoosek(1:6, 3);
alt = C(~(ismember(C, [1 3 5], 'rows') | ismember(C, [2 4 6], 'rows')), :);
A = [1 3 5; alt];
Z = zeros(n, 19);
for b = 1:n
    for j = 1:19
        on = false(1, 6); on(A(j, :)) = true;
        t2 = tau_grup({Y(b, on), Y(b, ~on)}, {SE(b, on), SE(b, ~on)});
        W = 1 ./ (SE(b, :).^2 + t2);
        w1 = sum(W(on)); w2 = sum(W(~on));
        Z(b, j) = (sum(W(on) .* Y(b, on)) / w1 - sum(W(~on) .* Y(b, ~on)) / w2) / sqrt(1 / w1 + 1 / w2);
    end
end
p1 = havuz(Z(:, 1), reshape(Z(:, 2:19), [], 1)); r1 = bh(p1, 0.10);
z0 = Z(~r1, 2:19);
if any(r1) && any(~r1), p = havuz(Z(:, 1), z0(:)); else p = p1; end
r = bh(p, 0.10);
fz = max(max(abs(Z - P2(:, 1:19)))); fp = max(abs(p - P2(:, 20))); fr = sum(r ~= logical(P2(:, 21)));
fprintf('BL: z farki %.3g, p farki %.3g, red farki %d, red %d\n', fz, fp, fr, sum(r));
if f1 <= 1e-9 && fz <= 1e-9 && fp <= 1e-9 && fr == 0, disp('GECTI'); else disp('KALDI'); end
end

function t2 = tau_grup(ys, ses)
Q = 0; Cc = 0; d = 0;
for g = 1:numel(ys)
    y = ys{g}; w = 1 ./ ses{g}.^2; m = sum(w .* y) / sum(w);
    Q = Q + sum(w .* (y - m).^2); Cc = Cc + sum(w) - sum(w.^2) / sum(w); d = d + numel(y) - 1;
end
t2 = max(0, (Q - d) / Cc);
end

function [S, c, t2] = basamak_ic(y, s)
E = numel(y); S = -inf; c = 0; t2 = 0;
for k = 3:E-3
    t = tau_grup({y(1:k), y(k+1:E)}, {s(1:k), s(k+1:E)});
    W = 1 ./ (s.^2 + t);
    w1 = sum(W(1:k)); w2 = sum(W(k+1:E));
    z2 = (sum(W(1:k) .* y(1:k)) / w1 - sum(W(k+1:E) .* y(k+1:E)) / w2)^2 / (1 / w1 + 1 / w2);
    if z2 > S, S = z2; c = k; t2 = t; end
end
end

function p = havuz(z, z0)
N0 = numel(z0); p = zeros(size(z));
for b = 1:numel(z), p(b) = (1 + sum(z0 >= z(b))) / (N0 + 1); end
end

function r = bh(p, q)
n = numel(p); [ps, o] = sort(p); k = find(ps <= q * (1:n)' / n, 1, 'last');
r = false(n, 1); if ~isempty(k), r(o(1:k)) = true; end
end
