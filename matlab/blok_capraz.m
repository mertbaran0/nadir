% blok_capraz.m
% 66. dal (C3): sifir dunya kalibrasyon sayimlarinin blok (Arecibo, 60 s) ve dosya (Lovell) duzeyinde yeniden orneklenmesi
% MATLAB'da BAGIMSIZ yeniden hesaplanir. Blok tablosu aday listelerinden kurulur; Python'un yeniden ornekleme indisleriyle
% (1 tabanli) pi* = kC/(kB+kC) ve dunya saati basina hiz* hesaplanir; %2.5 ve %97.5 yuzdelikleri numpy'nin dogrusal
% tanimiyla alinir; Clopper-Pearson araligi betainv ile. Girdi: data/blok_yeniden (py -I gercek/blok_yeniden.py ve
% ... matlab). Yalniz ASCII; dlmread.

function blok_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'blok_yeniden');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
gecti = true;

% --- Arecibo: 60 s bloklar, gun katmanli
ad = dlmread(fullfile(k, 'arecibo_aday.csv'), ',');
sa = dlmread(fullfile(k, 'arecibo_saat.csv'), ',');
kB = []; kC = []; h = [];
for g = 1:2
    hg = sa(sa(:, 1) == g, 2)'; n = numel(hg);
    a = ad(ad(:, 1) == g, :); j = floor(a(:, 2) / 60) + 1;
    kB = [kB accumarray(j(a(:, 3) == 1), 1, [n 1])']; %#ok<AGROW>
    kC = [kC accumarray(j(a(:, 3) == 2), 1, [n 1])']; %#ok<AGROW>
    h = [h hg]; %#ok<AGROW>
end
gecti = denetle('arecibo', kB, kC, h, 12, 4, dlmread(fullfile(k, 'arecibo_idx.csv'), ','), py(1, :)) && gecti;

% --- Lovell: dosya duzeyi
la = dlmread(fullfile(k, 'lovell_aday.csv'), ',');
hl = dlmread(fullfile(k, 'lovell_saat.csv'), ','); hl = hl(:)';
n = numel(hl);
kB = accumarray(la(la(:, 2) == 1, 1), 1, [n 1])'; kC = accumarray(la(la(:, 2) == 2, 1), 1, [n 1])';
gecti = denetle('lovell', kB, kC, hl, 8, 4, dlmread(fullfile(k, 'lovell_idx.csv'), ','), py(2, :)) && gecti;
if gecti, fprintf('BLOK CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('BLOK CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function ok = denetle(ad, kB, kC, h, nB, nC, idx, py)
KB = sum(kB(idx), 2); KC = sum(kC(idx), 2); S = sum(h(idx), 2);
T = KB + KC; g = T > 0;
pi = KC(g) ./ T(g); hiz = T ./ (S * (nB + nC));
ktop = sum(kB) + sum(kC); kc = sum(kC);
cp = [betainv(0.025, kc, ktop - kc + 1), betainv(0.975, kc + 1, ktop - kc)];
ml = [sum(kB) sum(kC) yuzdelik(pi, 2.5) yuzdelik(pi, 97.5) yuzdelik(hiz, 2.5) yuzdelik(hiz, 97.5) cp];
f = max(abs(ml - py));
pi0 = nC / (nB + nC);
fprintf('%s: kB %d  kC %d  pi blok [%.4f, %.4f]  pi0 %.4f icinde %d  hiz blok [%.4f, %.4f]  CP [%.4f, %.4f]  en buyuk fark %.2g\n', ...
    ad, ml(1), ml(2), ml(3), ml(4), pi0, ml(3) <= pi0 && pi0 <= ml(4), ml(5), ml(6), ml(7), ml(8), f);
ok = f <= 1e-9;
end

function q = yuzdelik(x, p)
% numpy.percentile varsayilani (dogrusal): konum p/100*(n-1), sifir tabanli
x = sort(x(:)); n = numel(x);
r = p / 100 * (n - 1); a = floor(r); b = min(a + 1, n - 1);
q = x(a + 1) + (r - a) * (x(b + 1) - x(a + 1));
end
