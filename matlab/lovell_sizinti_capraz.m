% lovell_sizinti_capraz.m
% 64. dal (F2): Lovell sizinti sayimi ve kapilari (K1 C ailesi, K2 R ailesi; S/N 8 + 15 toplam <= 4/80) MATLAB'da BAGIMSIZ
% yeniden hesaplanir. Girdi: data/lovell/sizinti/sizinti_sayisal.csv (sutunlar: aile 1=C 2=R, hedef S/N, v, y) ve
% ozet_py.csv (satir: aile, S/N, n, sizinti). Sizinti: v >= 6 ve v - y >= 0.5. Yalniz ASCII; dlmread.

function lovell_sizinti_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'lovell', 'sizinti');
x = dlmread(fullfile(k, 'sizinti_sayisal.csv'), ',');
py = dlmread(fullfile(k, 'ozet_py.csv'), ',');
duzey = [8 15 30 60 120]; adlar = {'C', 'R'};
gecti = true;
for a = 1:2
    for d = duzey
        s = x(:, 1) == a & x(:, 2) == d;
        n = sum(s); sz = sum(x(s, 3) >= 6 & x(s, 3) - x(s, 4) >= 0.5);
        p = py(py(:, 1) == a & py(:, 2) == d, :);
        ok = ~isempty(p) && p(3) == n && p(4) == sz;
        fprintf('%s S/N %3d: n %2d  sizinti %2d  (Python %d)\n', adlar{a}, d, n, sz, p(4));
        gecti = gecti && ok;
    end
    s = x(:, 1) == a & (x(:, 2) == 8 | x(:, 2) == 15);
    t = sum(x(s, 3) >= 6 & x(s, 3) - x(s, 4) >= 0.5); n = sum(s);
    fprintf('K%d (%s): %d / %d  -> %s\n', a, adlar{a}, t, n, ternary(t / n <= 4 / 80, 'TUTTU', 'TUTMADI'));
end
if gecti, fprintf('LOVELL SIZINTI CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('LOVELL SIZINTI CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function s = ternary(c, a, b)
    if c, s = a; else, s = b; end
end
