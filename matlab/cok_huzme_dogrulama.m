% cok_huzme_dogrulama.m
% Cok huzmeli EKK ayristirmasini MATLAB'da BAGIMSIZ tekrarlar: [g G] \ X, aci ve kosul sayisi.
% Girdi: data/matlab_cok_huzme/*.csv (araclar/cok_huzme_matlab_icin.py uretir). Yalniz ASCII; dlmread.

% === Python sonuclari ===
py_r_toplam = 268.60794106011122;
py_s_toplam = 1467.1113926892021;
py_aci = 43.900631173801315;
py_kosul = 2.481279551816268;
% ========================

TOL = 1e-7;
kok = fileparts(fileparts(mfilename('fullpath')));
klasor = fullfile(kok, 'data', 'matlab_cok_huzme');
fprintf('CSV klasoru: %s\n', klasor);
X = dlmread(fullfile(klasor, 'X.csv'), ',');
gG = dlmread(fullfile(klasor, 'gG.csv'), ',');
g = gG(:, 1); G = gG(:, 2);
fprintf('X: %d huzme x %d ornek\n', size(X, 1), size(X, 2));

C = [g G] \ X;                         % en kucuk kareler (2 x M)
ml_r_toplam = sum(C(1, :));
ml_s_toplam = sum(C(2, :));
cs = abs(g' * G) / (norm(g) * norm(G));
ml_aci = acosd(min(cs, 1));
ml_kosul = sqrt((1 + cs) / (1 - cs));

ad = {'r_toplam', 's_toplam', 'aci', 'kosul'};
ml = [ml_r_toplam, ml_s_toplam, ml_aci, ml_kosul];
py = [py_r_toplam, py_s_toplam, py_aci, py_kosul];
for i = 1:4
    fark = abs(ml(i) - py(i)) / max(abs(py(i)), 1);
    if fark <= TOL
        durum = 'GECTI';
    else
        durum = 'KALDI';
    end
    fprintf('%-9s MATLAB=%.17g  Python=%.17g  goreli fark=%.2e -> %s\n', ad{i}, ml(i), py(i), fark, durum);
end
