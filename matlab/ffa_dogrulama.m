% ffa_dogrulama.m
% 43. dal: FFA (moduller/rf/periyodiklik.py: ffa, profil_snr) ve Z blok karistirmayi (moduller/rf/sifir_aileleri.py:
% zaman_blok) MATLAB'da BAGIMSIZ tekrarlar. FFA, kaba kuvvet katlamayla (yinelemeli kayma tablosu) hesaplanir.
% Girdi: data/matlab_ffa/*.csv (araclar/ffa_matlab_icin.py). Yalniz ASCII; fonksiyon dosyasi.

function ffa_dogrulama()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_ffa');
fprintf('CSV klasoru: %s\n', k);
X = dlmread(fullfile(k, 'X.csv'), ',');
Fpy = dlmread(fullfile(k, 'F_py.csv'), ',');
[M, p] = size(X);
F = zeros(M, p);
for kk = 0:M - 1
    for i = 0:M - 1
        s = kayma(M, i, kk);
        F(kk + 1, :) = F(kk + 1, :) + X(i + 1, mod((0:p - 1) + s, p) + 1);
    end
end
f1 = max(abs(F(:) - Fpy(:)));
fprintf('FFA (kaba kuvvet): en buyuk fark %.2g\n', f1);
gecti = f1 <= 1e-10;
% kutu S/N (m = 27, genislikler 1 2 4 8)
spy = dlmread(fullfile(k, 'snr_py.csv'), ',');
m = 27; gen = [1 2 4 8];
sn = -inf(M, 1); sw = ones(M, 1);
for r = 1:M
    pr = F(r, :); ort = mean(pr);
    for w = gen
        ek = [pr pr(1:w)];
        t = zeros(1, p);
        for j = 1:p, t(j) = sum(ek(j:j + w - 1)); end
        v = max(t - w * ort) / sqrt(m * w * (1 - w / p));
        if v > sn(r), sn(r) = v; sw(r) = w; end
    end
end
f2 = max(abs(sn - spy(:, 1)));
fprintf('Kutu S/N: en buyuk fark %.2g, genislik uyusmayan %d\n', f2, sum(sw ~= spy(:, 2)));
gecti = gecti && f2 <= 1e-9 && all(sw == spy(:, 2));
% Z blok karistirma
x = dlmread(fullfile(k, 'z_x.csv'), ','); x = x(:)';
uz = dlmread(fullfile(k, 'z_uz.csv'), ','); uz = uz(:)';
perm = dlmread(fullfile(k, 'z_perm.csv'), ','); perm = perm(:)';
ypy = dlmread(fullfile(k, 'z_py.csv'), ','); ypy = ypy(:)';
n = numel(x);
sinir = 0;
for u = uz
    sinir(end + 1) = sinir(end) + max(1, round(u)); %#ok<AGROW>
end
sinir(end) = n;
y = [];
for b = perm
    y = [y x(sinir(b + 1) + 1:sinir(b + 2))]; %#ok<AGROW>
end
f3 = max(abs(y - ypy));
fprintf('Z blok: en buyuk fark %.2g, coklu kume esit %d\n', f3, isequal(sort(y), sort(x)));
gecti = gecti && f3 == 0 && isequal(sort(y), sort(x));
if gecti, fprintf('FFA DOGRULAMASI: GECTI\n'); else, fprintf('FFA DOGRULAMASI: KALDI\n'); end
end

function s = kayma(M, i, k)
if M == 1, s = 0; return; end
h = floor(k / 2);
if i < M / 2
    s = kayma(M / 2, i, h);
else
    s = (k - h) + kayma(M / 2, i - M / 2, h);
end
end
