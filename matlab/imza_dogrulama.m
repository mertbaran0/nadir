% imza_dogrulama.m
% Imza tarayicinin (6a) cikarimini MATLAB'da BAGIMSIZ tekrarlar: standartlastirma, model (lojistik ya da tek gizli
% katmanli tanh MLP), sicaklikli softmax, Mahalanobis BILINMIYOR payi ve ECE (10 kutu).
% Girdi: data/matlab_imza/*.csv (araclar/imza_matlab_icin.py uretir). Yalniz ASCII; dlmread.

TOL = 1e-9;
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_imza');
fprintf('CSV klasoru: %s\n', k);
oku = @(ad) dlmread(fullfile(k, ad), ',');

X = oku('X.csv'); y = oku('y.csv'); y = y(:);
ort = oku('ort.csv'); sap = oku('sap.csv'); T = oku('T.csv');
tur = oku('model_tur.csv');
merkez = oku('merkez.csv'); Sinv = oku('Sinv.csv'); q = oku('q.csv');
Pb = oku('beklenen_P.csv'); Ub = oku('beklenen_U.csv'); Ub = Ub(:); eb = oku('beklenen_ece.csv');
fprintf('%d ornek, %d ozellik, model turu %d\n', size(X, 1), size(X, 2), tur);

N = size(X, 1);
Z = (X - repmat(ort(:)', N, 1)) ./ repmat(sap(:)', N, 1);

W1 = oku('W1.csv'); b1 = oku('b1.csv');
if tur == 2
    W2 = oku('W2.csv'); b2 = oku('b2.csv');
    H = tanh(Z * W1 + repmat(b1(:)', N, 1));
    L = H * W2 + repmat(b2(:)', N, 1);
else
    L = Z * W1 + repmat(b1(:)', N, 1);
end
L = L / T;
L = L - repmat(max(L, [], 2), 1, size(L, 2));
P = exp(L); P = P ./ repmat(sum(P, 2), 1, size(P, 2));

% Mahalanobis: en yakin sinif merkezine uzaklik
K = size(merkez, 1);
d2 = zeros(N, K);
for c = 1:K
    D = Z - repmat(merkez(c, :), N, 1);
    d2(:, c) = sum((D * Sinv) .* D, 2);
end
d = sqrt(max(min(d2, [], 2), 0));
U = min(max((d - q(1)) / (q(2) - q(1)), 0), 1);

% ECE (yalniz dagilim ici: y > 0)
ic = y > 0;
Pi = P(ic, :); yi = y(ic);
[guven, tah] = max(Pi, [], 2);
dogru = double(tah == yi);
kenar = linspace(0, 1, 11);
e = 0;
for b = 1:10
    if b == 1
        s = guven <= kenar(2);
    else
        s = guven > kenar(b) & guven <= kenar(b + 1);
    end
    if any(s)
        e = e + mean(s) * abs(mean(dogru(s)) - mean(guven(s)));
    end
end

fP = max(abs(P(:) - Pb(:)));
fU = max(abs(U - Ub));
fE = abs(e - eb);
fprintf('olasilik max fark : %.3e\n', fP);
fprintf('BILINMIYOR max fark: %.3e\n', fU);
fprintf('ECE MATLAB %.6f  Python %.6f  fark %.3e\n', e, eb, fE);
fprintf('dagilim ici dogruluk (MATLAB): %.4f\n', mean(dogru));
if fP < TOL && fU < TOL && fE < TOL
    fprintf('SONUC: GECTI (tolerans %.0e)\n', TOL);
else
    fprintf('SONUC: KALDI\n');
end
