% f4_capraz.m
% 70. dal (F4): motor, FETCH ve Heimdall + FETCH hatlarinin esigi (esik dunyalarinda saatte 1 yanlis alarm), sinama
% darbelerini bulmasi ve motora karsi McNemar sayimlari MATLAB'da BAGIMSIZ yeniden hesaplanir. Girdi: data/f4/matlab/
% (py -I -X utf8 gercek/f4_standart.py matlab). Maske (acik sutunu) Python'dan girdi olarak gelir. Yalniz ASCII; dlmread.

function f4_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'f4', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
liste = dlmread(fullfile(k, 'liste.csv'), ',');
saat = dlmread(fullfile(k, 'parametre.csv'), ',');
adlar = {'motor', 'f4a', 'f4b'};
TOL = 0.05;
gecti = true;
bul_motor = [];
for i = 1:3
    x = dlmread(fullfile(k, [adlar{i} '.csv']), ',');
    rol = x(:, 1); acik = x(:, 2) == 1; dosya = x(:, 3); t = x(:, 4); p = x(:, 5); yg = x(:, 6); grup = x(:, 7);
    pB = sort(p(rol == 1 & acik), 'descend');
    izin = floor(1.0 * saat * 8);
    if numel(pB) <= izin
        esik = 0;
    else
        esik = pB(izin + 1) + eps(pB(izin + 1));   % (izin+1)'inci en yuksek puanin hemen ustu
    end
    kB = sum(p(rol == 1 & acik) >= esik);
    kC = sum(p(rol == 2 & acik) >= esik);
    ileri = rol == 3 & grup == 1 & p >= esik;
    bul = false(size(liste, 1), 1);
    for j = 1:size(liste, 1)
        bul(j) = any(ileri & dosya == liste(j, 1) & abs(t - liste(j, 2)) <= TOL + yg);
    end
    if i == 1, bul_motor = bul; end
    ym = sum(bul_motor & ~bul); ys = sum(bul & ~bul_motor);
    n = ym + ys;
    if n == 0, pm = 1; else, pm = min(1, 2 * binocdf(min(ym, ys), n, 0.5)); end
    ml = [esik sum(bul) kB kC ym ys];
    fark = max([abs(ml(1) - py(i, 1)) / max(py(i, 1), 1e-12), abs(ml(2:6) - py(i, 2:6))]);
    fprintf('%-5s esik %.10g  bulunan %2d/24  B_ustu %d  C_ustu %d  yalniz motor %2d  yalniz standart %d  McNemar P %.4g  en buyuk fark %.2g\n', ...
        adlar{i}, esik, sum(bul), kB, kC, ym, ys, pm, fark);
    gecti = gecti && fark <= 1e-12;
    if i > 1
        fprintf('  kapi S%d (b - c >= 0): %d  (1 tuttu, 0 tutmadi)\n', i - 1, (ym - ys) >= 0);
    end
end
if gecti, fprintf('F4 CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('F4 CAPRAZ DOGRULAMASI: KALDI\n'); end
end
