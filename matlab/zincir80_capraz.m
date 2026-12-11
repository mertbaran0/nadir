% zincir80_capraz.m
% 80: A5 fikir motoru zincirde. Python'un kazanclari ve 80 sifir dunya kazanci uzerinde MATLAB'da BAGIMSIZ: deneysel
% p = (1 + #{bos >= kazanc}) / (1 + 80), kabul p <= 0.05/4, karar sablonu (kabul edilenlerden en buyuk kazancli),
% F1 (sifir bolgelerde en az bir kabul; P(X >= k), X ~ Bin(n, 0.05)), F2 (pozitif: ters -> T1-, dizi -> T3), F4 (tam ile
% seyreltilmis kabul kararlarinin uyusmasi). Girdi: data/zincir80/matlab/ (py -I -X utf8 gercek/zincir_a5.py matlab).

function zincir80_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'zincir80', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
X = dlmread(fullfile(k, 'kapi.csv'), ',');
[no, kume, kabul, karar] = coz(X);
sif = unique(no(kume == 1)); yk = 0;
for b = sif', yk = yk + any(kabul(no == b)); end
n = numel(sif); P1 = 0;
for i = yk:n, P1 = P1 + exp(gammaln(n + 1) - gammaln(i + 1) - gammaln(n - i + 1) + i * log(0.05) + (n - i) * log(0.95)); end
if yk == 0, P1 = 1; end
dogru = 0; npoz = 0;
for b = unique(no(kume == 2 | kume == 3))'
    kk = kume(find(no == b, 1)); npoz = npoz + 1;
    dogru = dogru + (karar(b) == 2 && kk == 2) + (karar(b) == 4 && kk == 3);
end
fprintf('F1: sifir bolgelerde kabul %d/%d  P %.6g (Python %d, %.6g)  %s\n', yk, n, P1, py(1), py(2), tt(P1 >= 0.01));
fprintf('F2: pozitif dogru %d/%d (Python %d/%d)  %s\n', dogru, npoz, py(3), py(4), tt(dogru / max(npoz, 1) >= 0.8));
f = max([abs(yk - py(1)), abs(P1 - py(2)), abs(dogru - py(3)), abs(npoz - py(4))]);
T = dlmread(fullfile(k, 'tam.csv'), ',');
if ~isempty(T)
    [noT, ~, kabT] = coz(T);
    ayni = 0; nn = 0;
    for r = 1:size(T, 1)
        j = find(no == noT(r) & X(:, 3) == T(r, 3));
        if ~isempty(j), nn = nn + 1; ayni = ayni + (kabul(j) == kabT(r)); end
    end
    fprintf('F4: ayni karar %d/%d (Python %d/%d)\n', ayni, nn, py(5), py(6));
    f = max([f, abs(ayni - py(5)), abs(nn - py(6))]);
end
if f <= 1e-9, fprintf('80 CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('80 CAPRAZ DOGRULAMASI: KALDI (fark %.2g)\n', f); end
end

function [no, kume, kabul, karar] = coz(X)
no = X(:, 1); kume = X(:, 2); s = X(:, 3); kaz = X(:, 4); bos = X(:, 5:end);
p = (1 + sum(bos >= repmat(kaz, 1, size(bos, 2)), 2)) / (1 + size(bos, 2));
kabul = p <= 0.05 / 4;
karar = zeros(max([no; 1]), 1);
for b = unique(no)'
    j = find(no == b & kabul);
    if ~isempty(j), [~, e] = max(kaz(j)); karar(b) = s(j(e)); end
end
end

function s = tt(v)
if v, s = 'TUTTU'; else, s = 'TUTMADI'; end
end
