% yalniz_dm_capraz.m
% 63. dal (F6): ayirici tani ile yalniz-DM (kimlik) taban cizgisinin aday bazinda eslestirmesi ve kesin iki yonlu McNemar
% MATLAB'da BAGIMSIZ yeniden hesaplanir. Girdi: data/tani_dm/{lovell,arecibo}_{G,S}.csv (sutun 1 tani H1, sutun 2 kimlik
% evet) ve beklenen_py.csv (gercek/yalniz_dm.py). Yalniz ASCII; dlmread.

function yalniz_dm_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'tani_dm');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
adlar = {'lovell_G', 'lovell_S', 'arecibo_G', 'arecibo_S'};
gecti = true;
for i = 1:4
    x = dlmread(fullfile(k, [adlar{i} '.csv']), ',');
    t = x(:, 1) == 1; d = x(:, 2) == 1;
    ikisi = sum(t & d); b = sum(d & ~t); c = sum(t & ~d); hic = sum(~t & ~d);
    n = b + c;
    if n == 0, p = 1; else, p = min(1, 2 * binocdf(min(b, c), n, 0.5)); end
    ml = [ikisi b c hic p];
    f = max(abs(ml - py(i, :)));
    fprintf('%-10s ikisi %3d  b %2d  c %2d  hicbiri %3d  McNemar P %.6g  en buyuk fark %.2g\n', adlar{i}, ikisi, b, c, hic, p, f);
    gecti = gecti && f <= 1e-12;
end
L1 = py(2, 5) < 0.05 && py(2, 2) > py(2, 3) && (py(1, 2) - py(1, 3)) <= 1;
fprintf('L1 (Lovell): %d  (1 tuttu, 0 tutmadi)\n', L1);
if gecti, fprintf('YALNIZ DM CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('YALNIZ DM CAPRAZ DOGRULAMASI: KALDI\n'); end
end
