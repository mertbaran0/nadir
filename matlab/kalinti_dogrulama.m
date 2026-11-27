% kalinti_dogrulama.m
% 42. dal: kalinti muayenesinin sayisal cekirdegini (moduller/rf/kalinti_karo.py: karo istatistikleri;
% cekirdek/kalinti_muayene.py: Fisher birlestirme, Benjamini-Hochberg) MATLAB'da BAGIMSIZ tekrarlar.
% Girdi: data/matlab_kalinti/*.csv (araclar/kalinti_matlab_icin.py). Yalniz ASCII; fonksiyon dosyasi.

function kalinti_dogrulama()
TOL = 1e-8;
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_kalinti');
fprintf('CSV klasoru: %s\n', k);
x = dlmread(fullfile(k, 'x.csv'), ',');
m = logical(dlmread(fullfile(k, 'm.csv'), ','));
ic = dlmread(fullfile(k, 'ic.csv'), ',');
tsamp = ic(1); blok = ic(2); nalt = ic(3);
py = dlmread(fullfile(k, 'karo_py.csv'), ',');
aktif = find(m);
sinir = round(linspace(0, numel(aktif), nalt + 1));
% numpy array_split: ilk (n mod nalt) grup bir fazla
n = numel(aktif); q = floor(n / nalt); r = mod(n, nalt);
boy = q * ones(1, nalt); boy(1:r) = q + 1; ust = cumsum(boy); alt = [1 ust(1:end-1) + 1];
L = max(round(blok / tsamp), 8);
nt = floor(size(x, 2) / L);
ml = zeros(nt * nalt, 4);
satir = 0;
for i = 1:nt
    for b = 1:nalt
        satir = satir + 1;
        g = aktif(alt(b):ust(b));
        X = x(g, (i - 1) * L + 1:i * L);
        v = mean(X(:) .^ 2);
        ml(satir, 1) = v - 1;
        ml(satir, 2) = mean(X(:) .^ 4) / v ^ 2 - 3;
        seri = sum(X, 1) / sqrt(numel(g));
        ml(satir, 3) = kutu(seri, [1 4 16 64]);
        ml(satir, 4) = acf_tepe(seri, 10);
    end
end
fark = max(abs(ml(:) - py(:)) ./ max(1, abs(py(:))));
fprintf('karo istatistikleri: en buyuk goreli fark %.2g\n', fark);
gecti = fark <= TOL;
P = dlmread(fullfile(k, 'fisher_girdi.csv'), ',');
fpy = dlmread(fullfile(k, 'fisher_py.csv'), ','); fpy = fpy(:);
f = zeros(size(P, 1), 1);
for i = 1:size(P, 1)
    f(i) = 1 - chi2cdf(-2 * sum(log(P(i, :))), 2 * size(P, 2));
end
ff = max(abs(f - fpy) ./ max(1e-300, fpy));
fprintf('Fisher: en buyuk goreli fark %.2g\n', ff);
gecti = gecti && ff <= 1e-6;
bpy = logical(dlmread(fullfile(k, 'bh_py.csv'), ',')); bpy = bpy(:);
[s, sira] = sort(f);
nn = numel(f);
gec = s <= 0.05 * (1:nn)' / nn;
bb = false(nn, 1);
if any(gec), bb(sira(1:find(gec, 1, 'last'))) = true; end
fprintf('BH: uyusmayan %d / %d\n', sum(bb ~= bpy), nn);
gecti = gecti && all(bb == bpy);
if gecti, fprintf('KALINTI DOGRULAMASI: GECTI\n'); else, fprintf('KALINTI DOGRULAMASI: KALDI\n'); end
end

function v = kutu(seri, gen)
med = median(seri); s = 1.4826 * median(abs(seri - med)); if s <= 0, s = 1; end
z = (seri - med) / s;
c = [0 cumsum(z)];
v = -inf;
for w = gen
    if w > numel(z), break; end
    v = max(v, max(c(w + 1:end) - c(1:end - w)) / sqrt(w));
end
end

function a = acf_tepe(seri, en_az)
z = seri - mean(seri); n = numel(z);
if n < 4 * en_az, a = 0; return; end
F = fft(z, 2 * n);
r = real(ifft(F .* conj(F))); r = r(1:n);
if r(1) <= 0, a = 0; return; end
r = r / r(1);
a = max(r(en_az + 1:floor(n / 3)));
end
