% 49 capraz dogrulama: beta-binom momentler, yinelemeli kirpma, LOO blok kuyruk p'leri, O ve argmax blok.
% 49b: 1e-6 esikli kirpma kumesi ve onyukleme referansi (p0, rho0) da karsilastirilir.
% Python'dan bagimsiz yazildi (betabinom kuyrugu gammaln ile). Girdi data/matlab_olay/ (py -I gercek/olay_49.py matlab).
% Calistirma (proje kokunde): addpath(fullfile(pwd,'matlab')); olay_capraz
function olay_capraz(D)
% D (istege bagli): girdi klasoru. 65. dal (F5): fullfile(pwd,'data','matlab_olay_f5') (20 kontrol yildizi).
if nargin < 1, D = fullfile(pwd, 'data', 'matlab_olay'); end
PY = csvread(fullfile(D, 'python.csv'));
f = 0; fb = 0; fr = 0;
for i = 0:size(PY, 1) - 1
    A = csvread(fullfile(D, sprintf('seri%d.csv', i))); k = A(:, 1)'; n = A(:, 2)';
    pt = csvread(fullfile(D, sprintf('ptek%d.csv', i)))';
    [O, b0, L, ptek] = oc_olay(k, n);
    f = max([f, abs(O - PY(i+1, 1)) / max(1, O), max(abs(log10(max(ptek, 1e-300)) - log10(max(pt, 1e-300))))]);
    fb = fb + (b0 ~= PY(i+1, 2)) + (L ~= PY(i+1, 3));
    % 49b: 1e-6 esikli kirpma kumesi ve onyukleme referansi (p0, rho0)
    T6 = oc_kirp(k, n, 1e-6); [p0, r0] = oc_mom(k(~T6), n(~T6));
    fb = fb + (sum(T6) ~= PY(i+1, 6));
    fr = max([fr, abs(p0 - PY(i+1, 4)) / p0, abs(r0 - PY(i+1, 5)) / max(r0, 1e-300)]);
end
fprintf('en buyuk fark %.3g, blok/kume farki %d, referans farki %.3g\n', f, fb, fr);
if f <= 1e-9 && fb == 0 && fr <= 1e-12, disp('GECTI'); else disp('KALDI'); end
end

function [p, rho] = oc_mom(k, n)
E = numel(k); p = max(sum(k) / sum(n), 0.5 / sum(n));
if E < 2, rho = 0; return; end
R = sum((k - n * p).^2 ./ (n * p * (1 - p))) / (E - 1);
n0 = (sum(n) - sum(n.^2) / sum(n)) / (E - 1);
if n0 > 1, rho = max(0, (R - 1) / (n0 - 1)); else rho = 0; end
rho = min(rho, 0.999);
end

function s = oc_sf(k, n, p, rho)
if k <= 0, s = 1; return; end
j = k:n;
if rho <= 0
    lp = gammaln(n + 1) - gammaln(j + 1) - gammaln(n - j + 1) + j * log(p) + (n - j) * log1p(-p);
else
    a = p * (1 - rho) / rho; b = (1 - p) * (1 - rho) / rho;
    lp = gammaln(n + 1) - gammaln(j + 1) - gammaln(n - j + 1) + gammaln(j + a) + gammaln(n - j + b) ...
         - gammaln(n + a + b) - gammaln(a) - gammaln(b) + gammaln(a + b);
end
m = max(lp); s = min(1, exp(m) * sum(exp(lp - m)));
end

function T = oc_kirp(k, n, esik)
E = numel(k); if nargin < 3, esik = 0.01 / E; end
r = k ./ n; T = r > median(r);
for it = 1:5
    yeni = false(1, E);
    for e = 1:E
        dis = ~T; dis(e) = false;
        if sum(dis) < 3, continue; end
        [p, rho] = oc_mom(k(dis), n(dis));
        yeni(e) = oc_sf(k(e), n(e), p, rho) < esik;
    end
    if all(yeni == T), break; end
    T = yeni;
end
end

function [O, b0, L, ptek] = oc_olay(k, n)
E = numel(k); T = oc_kirp(k, n);
O = -inf; b0 = 0; L = 0; ptek = zeros(1, E);
for LL = 1:2
    for s = 1:E - LL + 1
        dis = ~T; dis(s:s+LL-1) = false;
        if sum(dis) < 3, dis = true(1, E); dis(s:s+LL-1) = false; end
        [p, rho] = oc_mom(k(dis), n(dis));
        pb = oc_sf(sum(k(s:s+LL-1)), sum(n(s:s+LL-1)), p, rho);
        if LL == 1, ptek(s) = pb; end
        v = -log10(max(pb, 1e-300));
        if v > O, O = v; b0 = s; L = LL; end
    end
end
end
