% oz_kalibrasyon_dogrulama.m
% 41. dal: kalibrasyon denetcisini (cekirdek/kalibrasyon_denetci.py) MATLAB'da BAGIMSIZ tekrarlar: esik kurali (saatte 1),
% (b) kosullu binom + iki ornek KS, (c) kosullu binom, aile hizlari ve Poisson %95 araliklari (gaminv), karar (gecerli /
% aralikli / yok). Girdi: data/matlab_ozkal/*.csv (araclar/oz_kalibrasyon_matlab_icin.py). Yalniz ASCII; dlmread.

function oz_kalibrasyon_dogrulama(k)
% k (istege bagli): CSV klasoru. Verilmezse data/matlab_ozkal (41. dal). 62. dal (F1): data/matlab_ozkal_f1/<gun>.
TOL = 1e-6;
kok = fileparts(fileparts(mfilename('fullpath')));
if nargin < 1, k = fullfile(kok, 'data', 'matlab_ozkal'); end
fprintf('CSV klasoru: %s\n', k);
adlar = strsplit(strtrim(fileread(fullfile(k, 'aileler.txt'))), sprintf('\n'));
ortak = dlmread(fullfile(k, 'ortak_py.csv'), ',');
gecti = true;

% --- esik: birincil aile C
eC = okuv(fullfile(k, 'C_esik.csv')); icC = dlmread(fullfile(k, 'C_ic.csv'), ',');
izin = floor(icC(1));
s = sort(eC, 'descend');
esik = s(izin + 1);
esik = esik + eps(esik);            % Python: nextafter(s[izin], +inf)
fark = abs(esik - ortak(1));
fprintf('esik: MATLAB %.12g  Python %.12g  fark %.2g\n', esik, ortak(1), fark);
gecti = gecti && fark <= 1e-9 * max(1, abs(esik));

alt_tum = inf; ust_tum = -inf; aralikli = false; los = []; his = [];
for i = 1:numel(adlar)
    ad = strtrim(adlar{i});
    ic = dlmread(fullfile(k, [ad '_ic.csv']), ',');
    py = dlmread(fullfile(k, [ad '_py.csv']), ',');
    e = okuv(fullfile(k, [ad '_esik.csv'])); d = okuv(fullfile(k, [ad '_denetim.csv']));
    g = okuv(fullfile(k, [ad '_aletg.csv'])); w = okuv(fullfile(k, [ad '_aletd.csv']));
    % (b)
    p_hiz = binom2(numel(w), numel(g) + numel(w), ic(4) / (ic(3) + ic(4)));
    p_dag = ks2(g, w);
    % (c) ve hizlar
    kB = sum(e >= esik); kC = sum(d >= esik);
    if ic(2) > 0 && ~isempty(d)
        c_p = binom2(kC, kB + kC, ic(2) / (ic(1) + ic(2)));
        if c_p < 0.01, aralikli = true; end
    else
        c_p = -1;
    end
    kk = kB + kC; ss = ic(1) + ic(2);
    [lo, hi] = poi(kk);
    hiz = kk / ss;
    kume_alt = kB / ic(1); [~, h1] = poi(kB); kume_ust = h1 / ic(1);
    if ic(2) > 0 && ~isempty(d)
        kume_alt = min(kume_alt, kC / ic(2)); [~, h2] = poi(kC); kume_ust = max(kume_ust, h2 / ic(2));
    end
    ml = [p_hiz p_dag c_p hiz lo / ss hi / ss kume_alt kume_ust];
    f = max(abs(ml - py));
    fprintf('%s: p_hiz %.6g  p_dag %.6g  c_p %.6g  hiz %.6g  en buyuk fark %.2g\n', ad, p_hiz, p_dag, c_p, hiz, f);
    gecti = gecti && f <= TOL;
    alt_tum = min([alt_tum hiz kume_alt]); ust_tum = max([ust_tum hi / ss kume_ust]);
    los(end + 1) = lo / ss; his(end + 1) = hi / ss; %#ok<AGROW>
end
if max(los) > min(his), aralikli = true; end
durum = 1 + aralikli;
fprintf('hiz araligi: MATLAB [%.6g, %.6g]  Python [%.6g, %.6g]\n', alt_tum, ust_tum, ortak(3), ortak(4));
fprintf('durum: MATLAB %d  Python %d  (1 gecerli, 2 aralikli, 3 yok)\n', durum, ortak(5));
gecti = gecti && abs(alt_tum - ortak(3)) <= TOL && abs(ust_tum - ortak(4)) <= TOL && durum == ortak(5);
if gecti, fprintf('OZ KALIBRASYON DOGRULAMASI: GECTI\n'); else, fprintf('OZ KALIBRASYON DOGRULAMASI: KALDI\n'); end
end   % oz_kalibrasyon_dogrulama

function v = okuv(yol)
    if exist(yol, 'file') ~= 2, v = []; return; end
    t = strtrim(fileread(yol));
    if isempty(t), v = []; else, v = dlmread(yol, ','); v = v(:)'; end
end

function p = binom2(kk, n, q)
    if n == 0, p = 1; return; end
    pm = binopdf(0:n, n, q);
    p = min(1, sum(pm(pm <= pm(kk + 1) * (1 + 1e-9))));
end

function p = ks2(x, y)
    x = sort(x(:)); y = sort(y(:)); n = numel(x); m = numel(y);
    if n == 0 || m == 0, p = 1; return; end
    t = [x; y];
    Fx = arrayfun(@(v) sum(x <= v), t) / n; Fy = arrayfun(@(v) sum(y <= v), t) / m;
    z = sqrt(n * m / (n + m)) * max(abs(Fx - Fy));
    if z < 1e-8, p = 1; return; end
    j = 1:100;
    p = min(max(2 * sum((-1) .^ (j - 1) .* exp(-2 * j .^ 2 * z ^ 2)), 0), 1);
end

function [lo, hi] = poi(kk)
    if kk == 0, lo = 0; else, lo = gaminv(0.025, kk, 1); end
    hi = gaminv(0.975, kk + 1, 1);
end
