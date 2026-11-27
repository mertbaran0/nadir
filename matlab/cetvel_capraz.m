% cetvel_capraz.m
% 62. dal (F1): CNN icin kalibrasyon sertifikasi ve DM yan bant cetveli MATLAB'da BAGIMSIZ yeniden hesaplanir.
% 1) Her gun icin oz_kalibrasyon_dogrulama(klasor) (41. dal algoritmasi). 2) Birlesik sertifika araligi (Garwood %95).
% 3) Uc degiskede (i tumu; ii DM 612-620 haric; iii ayrica 57644 t > 5960 s haric) yan bant sayimi k, yan bant payi f,
% etkin saat, cetvel hizi ve araligi, sertifikayla ortusme. Girdi: data/matlab_ozkal_f1 (araclar/f1_matlab_icin.py).
% Yalniz ASCII; dlmread.

function cetvel_capraz()
TOL = 1e-9;
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_ozkal_f1');
gunler = strsplit(strtrim(fileread(fullfile(k, 'gunler.txt'))), sprintf('\n'));
for i = 1:numel(gunler)
    fprintf('\n--- gun %s ---\n', strtrim(gunler{i}));
    oz_kalibrasyon_dogrulama(fullfile(k, strtrim(gunler{i})));
end
gecti = true;

% birlesik sertifika
b = dlmread(fullfile(k, 'birlesik_py.csv'), ',');
[lo, hi] = poi(b(1));
f = max(abs([lo / b(2), hi / b(2)] - b(3:4)));
fprintf('\nbirlesik sertifika: %d aday / %.4f sa -> [%.6g, %.6g]  fark %.2g\n', b(1), b(2), lo / b(2), hi / b(2), f);
gecti = gecti && f <= TOL;

Y = [455 530; 610 645];
py = dlmread(fullfile(k, 'cetvel_py.csv'), ',');
for d = 1:3
    kt = 0; et = 0; kg = zeros(1, 2); fg = zeros(1, 2);
    for i = 1:numel(gunler)
        g = strtrim(gunler{i});
        il = okum(fullfile(k, g, 'cetvel_ileri.csv'), 3);
        dn = okum(fullfile(k, g, 'cetvel_dunya.csv'), 2);
        saat = dlmread(fullfile(k, g, 'cetvel_saat.csv'), ',');
        sec_i = yanda(il(:, 2), Y) & il(:, 3) == 0 & degiske(g, il(:, 1), il(:, 2), d);
        kg(i) = sum(sec_i);
        fg(i) = mean(yanda(dn(:, 2), Y) & degiske(g, dn(:, 1), dn(:, 2), d));
        kt = kt + kg(i); et = et + saat * fg(i);
    end
    [lo, hi] = poi(kt);
    uyumlu = (lo / et <= b(4)) && (hi / et >= b(3));
    ml = [kg(1) fg(1) kg(2) fg(2) kt et kt / et lo / et hi / et uyumlu];
    f = max(abs(ml - py(d, 2:end)));
    fprintf('degiske %d: k = %d, etkin saat %.4f, hiz %.4f [%.4f, %.4f], uyumlu %d  en buyuk fark %.2g\n', ...
        d, kt, et, kt / et, lo / et, hi / et, uyumlu, f);
    gecti = gecti && f <= TOL;
end
if gecti, fprintf('CETVEL CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('CETVEL CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function v = okum(yol, n)
    t = strtrim(fileread(yol));
    if isempty(t), v = zeros(0, n); else, v = dlmread(yol, ','); end
end

function m = yanda(dm, Y)
    m = (dm >= Y(1, 1) & dm <= Y(1, 2)) | (dm >= Y(2, 1) & dm <= Y(2, 2));
end

function m = degiske(g, t, dm, d)
    m = true(size(dm));
    if d >= 2, m = m & ~(dm >= 612 & dm <= 620); end
    if d >= 3 && strcmp(g, '57644'), m = m & ~(t > 5960); end
end

function [lo, hi] = poi(kk)
    if kk == 0, lo = 0; else, lo = gaminv(0.025, kk, 1); end
    hi = gaminv(0.975, kk + 1, 1);
end
