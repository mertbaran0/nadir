% zaman_degisim_capraz.m
% 47a. dal: cekirdek/zaman_degisim.py (dl_tau2, basamak, permutasyon p) MATLAB'da BAGIMSIZ tekrarlanir.
% Basamak istatistigi her bolme icin dogrudan (cumsum'suz) hesaplanir. Girdi: data/matlab_zaman/*.csv
% (python araclar/zaman_matlab_icin.py). Yalniz ASCII; fonksiyon dosyasi.

function zaman_degisim_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_zaman');
Y = dlmread(fullfile(k, 'Y.csv'), ',');
SE = dlmread(fullfile(k, 'SE.csv'), ',');
P = dlmread(fullfile(k, 'P.csv'), ',');
R = dlmread(fullfile(k, 'sonuc_py.csv'), ',');
n = size(Y, 1);
ft = zeros(n, 1); fs = zeros(n, 1); fc = zeros(n, 1); fp = zeros(n, 1);
for i = 1:n
    y = Y(i, :); se = SE(i, :);
    t2 = dl(y, se);
    [S, c] = basamak(y, se, t2);
    Sp = zeros(size(P, 1), 1);
    for b = 1:size(P, 1)
        Sp(b) = basamak(y(P(b, :)), se(P(b, :)), t2);
    end
    p = (1 + sum(Sp >= S - 1e-12)) / (size(P, 1) + 1);
    ft(i) = abs(t2 - R(i, 1)); fs(i) = abs(S - R(i, 2)) / max(1, abs(R(i, 2)));
    fc(i) = abs(c - R(i, 3)); fp(i) = abs(p - R(i, 4));
end
fprintf('tau2 en buyuk fark: %.3g\n', max(ft));
fprintf('S en buyuk goreli fark: %.3g\n', max(fs));
fprintf('donem farki (toplam): %d\n', sum(fc));
fprintf('p en buyuk fark: %.3g\n', max(fp));
if max(ft) <= 1e-9 && max(fs) <= 1e-9 && sum(fc) == 0 && max(fp) == 0
    fprintf('SONUC: GECTI\n');
else
    fprintf('SONUC: KALDI\n');
end
end

function t2 = dl(y, se)
w = 1 ./ max(se, 1e-12).^2;
m = sum(w .* y) / sum(w);
Q = sum(w .* (y - m).^2);
C = sum(w) - sum(w.^2) / sum(w);
t2 = max(0, (Q - (numel(y) - 1)) / C);
end

function [S, c] = basamak(y, se, t2)
E = numel(y); w = 1 ./ (se.^2 + t2);
S = -Inf; c = 0;
for kk = 3:E - 3
    a = 1:kk; b = kk + 1:E;
    m1 = sum(w(a) .* y(a)) / sum(w(a)); m2 = sum(w(b) .* y(b)) / sum(w(b));
    z2 = (m1 - m2)^2 / (1 / sum(w(a)) + 1 / sum(w(b)));
    if z2 > S
        S = z2; c = kk;
    end
end
end
