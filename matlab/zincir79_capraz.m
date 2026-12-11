% zincir79_capraz.m
% 79: A7 + A10 terfi kurali zincirin K4 ciktisinda. Python'un tanimlayicilari ve puanlari uzerinde MATLAB'da BAGIMSIZ:
% s0 (kalibrasyon puanlarinin 95. yuzdeligi, numpy dogrusal ara deger), T + C havuzunda (puan >= s0, aciklik >= 0.02)
% uyeler arasi RMS uzaklik <= d0 baglantili bilesenler ve >= 5 bagimsiz gozlemli kume sayisi, A3 Poisson P(X >= n).
% Girdi: data/zincir79/matlab/ (py -I -X utf8 gercek/zincir_a7a10.py matlab). Toolbox gerektirmez.

function zincir79_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'zincir79', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
kal = dlmread(fullfile(k, 'kal.csv'));
s0 = yuzdelik(kal, 95);
hv = dlmread(fullfile(k, 'havuz.csv'), ',');
d0 = py(2);
g = hv(:, 1); p = hv(:, 2); T = hv(:, 3:end);
sec = p >= s0 & (max(T, [], 2) - min(T, [], 2)) >= 0.02;
g = g(sec); T = T(sec, :); n = size(T, 1);
ata = 1:n;
for i = 1:n
    for j = i + 1:n
        if sqrt(mean((T(i, :) - T(j, :)).^2)) <= d0
            a = kok_bul(ata, i); b = kok_bul(ata, j); ata(a) = b;
        end
    end
end
kume = 0;
if n >= 5
    kokler = arrayfun(@(i) kok_bul(ata, i), 1:n);
    for r = unique(kokler)
        if numel(unique(g(kokler == r))) >= 5, kume = kume + 1; end
    end
end
mu = py(5) / 8; nI = py(4);
if nI <= 0, P = 1; else, P = 1 - sum(exp(-mu) * mu.^(0:nI - 1) ./ factorial(0:nI - 1)); end
fprintf('s0 %.10g (Python %.10g)  secilen havuz uyesi %d  oneri %d (Python %d)\n', s0, py(1), n, kume, py(3));
fprintf('A3: ileri K4 %d, beklenen %.3g, P %.6g (Python %.6g)\n', nI, mu, P, py(6));
f = max([abs(s0 - py(1)) / abs(py(1)), abs(kume - py(3)), abs(P - py(6))]);
if f <= 1e-9, fprintf('79 CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('79 CAPRAZ DOGRULAMASI: KALDI (fark %.2g)\n', f); end
end

function r = kok_bul(ata, i)
r = i; while ata(r) ~= r, r = ata(r); end
end

function q = yuzdelik(x, p)
x = sort(x(:)); n = numel(x);
h = (n - 1) * p / 100; a = floor(h); b = min(a + 1, n - 1);
q = x(a + 1) + (h - a) * (x(b + 1) - x(a + 1));
end
