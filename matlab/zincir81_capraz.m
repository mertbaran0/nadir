% zincir81_capraz.m
% 81: butun zincir sinavi. Python'un satir duzeyi girdilerinden MATLAB'da BAGIMSIZ: taze dunyalarda donmus esiklerle
% asim sayilari (Y_E: H1 ve puan >= sinif esigi; Y_S: puan >= sinif esigi) ve Z2 iki yonlu iki terimli P (pay 0.5);
% taze eklemelerde yonetici/kuresel McNemar (Z3a) ve 78'e gore tek yonlu Fisher (Z3b); A5 deneysel p ve Z5b; son etiket
% sayimi. Girdi: data/zincir81/matlab/ (py -I -X utf8 gercek/zincir_sinav.py matlab).

function zincir81_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'zincir81', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
T = dlmread(fullfile(k, 'taze.csv'), ',');
E = dlmread(fullfile(k, 'esik.csv'), ',');
eE = E(1:3); eS = E(5:7); gE = E(4); gS = E(8); nTE = E(9); nTS = E(10); ay = E(11); an = E(12);
c = T(:, 2) + 1; acik = T(:, 1) == 1; h1 = T(:, 3) == 1; p = T(:, 4);
nFE = sum(acik & h1 & p >= eE(c)');
nFS = sum(acik & p >= eS(c)');
P2E = ikiyon(nFE, nTE + nFE); P2S = ikiyon(nFS, nTS + nFS);
fprintf('Z2: Y_E asim T %d taze %d P %.6g (Python %d, %.6g)  Y_S T %d taze %d P %.6g (Python %d, %.6g)  %s\n', ...
    nTE, nFE, P2E, py(1), py(3), nTS, nFS, P2S, py(2), py(4), tt(min(P2E, P2S) >= 0.01));
X = dlmread(fullfile(k, 'ekle.csv'), ',');
cx = X(:, 1) + 1; px = X(:, 3);
yS = px >= eS(cx)'; yK = px >= gS;
a = sum(yS & ~yK); b = sum(yK & ~yS); n = a + b; P3a = 0;
for i = a:n, P3a = P3a + exp(lc(n, i) - n * log(2)); end
if n == 0, P3a = 1; end
s = sum(yS); n1 = numel(yS); KK = s + ay; NN = n1 + an; P3b = 0;
for i = max(0, n1 - (NN - KK)):s, P3b = P3b + exp(lc(KK, i) + lc(NN - KK, n1 - i) - lc(NN, n1)); end
fprintf('Z3a: yalniz yonetici %d, yalniz kuresel %d, P %.6g (Python %d, %d, %.6g)  %s\n', a, b, P3a, py(5), py(6), py(7), tt(P3a < 0.05));
fprintf('Z3b: taze %d/%d, 78 %d/%d, P %.6g (Python %d/%d, %.6g)  %s\n', s, n1, ay, an, P3b, py(8), py(9), py(10), tt(P3b >= 0.01));
f = max([abs(nFE - py(1)), abs(nFS - py(2)), abs(P2E - py(3)), abs(P2S - py(4)), abs(a - py(5)), abs(b - py(6)), ...
    abs(P3a - py(7)) / max(py(7), 1e-300), abs(s - py(8)), abs(n1 - py(9)), abs(P3b - py(10))]);
A = dlmread(fullfile(k, 'a5.csv'), ',');
nb = 0; yb = 0; P5 = NaN;
if ~isempty(A)
    pa = (1 + sum(A(:, 4:end) >= repmat(A(:, 3), 1, size(A, 2) - 3), 2)) / (size(A, 2) - 2);
    kab = pa <= 0.05 / 4; ub = unique(A(:, 1)); nb = numel(ub);
    for j = ub', yb = yb + any(kab(A(:, 1) == j)); end
    P5 = 0;
    for i = yb:nb, P5 = P5 + exp(lc(nb, i) + i * log(0.05) + (nb - i) * log(0.95)); end
    if yb == 0, P5 = 1; end
    fprintf('Z5b: A5 kabul edilen bolge %d/%d  P %.6g (Python %d/%d, %.6g)  %s\n', yb, nb, P5, py(11), py(12), py(13), tt(P5 >= 0.01));
    f = max([f, abs(yb - py(11)), abs(nb - py(12)), abs(P5 - py(13))]);
end
et = dlmread(fullfile(k, 'etiket.csv'), ',');
cnt = zeros(1, 5);
for i = 0:4, cnt(i + 1) = sum(et == i); end
fprintf('Z4: son etiket tespit %d, K1 %d, K2 %d, K3 %d, K4 %d, toplam %d (Python %s)\n', cnt, numel(et), mat2str(py(14:18)));
f = max([f, max(abs(cnt - py(14:18)))]);
if f <= 1e-9, fprintf('81 CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('81 CAPRAZ DOGRULAMASI: KALDI (fark %.2g)\n', f); end
end

function v = lc(n, i)
v = gammaln(n + 1) - gammaln(i + 1) - gammaln(n - i + 1);
end

function P = ikiyon(kk, n)
if n == 0, P = 1; return; end
pm = exp(arrayfun(@(i) lc(n, i), 0:n) - n * log(2));
P = min(1, sum(pm(pm <= pm(kk + 1) * (1 + 1e-9))));
end

function s = tt(v)
if v, s = 'TUTTU'; else, s = 'TUTMADI'; end
end
