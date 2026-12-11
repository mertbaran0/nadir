% tam_motor75_capraz.m
% 75a: butun motor (cekirdek dongusu + ayirici tani, yalniz H1 adaylari) icin esik (d33-d40 saatte 1 yanlis alarm),
% denetim dunyasi (d41-d44) kalibrasyonu, sinama darbelerini bulma (E: S/N, E_N: dondurulmus ag) ve G2 (E_N, 72. dal
% ag N'den cok bulur, tek yonlu kesin McNemar) MATLAB'da BAGIMSIZ yeniden hesaplanir. Girdi: data/tam_motor75/matlab/
% (py -I -X utf8 gercek/tam_motor_75.py matlab). Maske (acik sutunu) Python'dan gelir. Yalniz ASCII; dlmread.

function tam_motor75_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'tam_motor75', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
liste = dlmread(fullfile(k, 'liste.csv'), ',');
saat = dlmread(fullfile(k, 'parametre.csv'), ',');
bul_N = dlmread(fullfile(k, 'N_bul.csv'), ',') == 1;
bul_N = bul_N(:);
adlar = {'E', 'E_N'};
kapi_C = {'C_E', 'C_EN'};
TOL = 0.05; sT = 8 * saat; sC = 4 * saat;
gecti = true;
for i = 1:2
    x = dlmread(fullfile(k, [adlar{i} '.csv']), ',');
    rol = x(:, 1); acik = x(:, 2) == 1; dosya = x(:, 3); t = x(:, 4); p = x(:, 5);
    pT = sort(p(rol == 1 & acik), 'descend');
    izin = floor(1.0 * sT);
    if numel(pT) <= izin
        esik = 0;
    else
        esik = pT(izin + 1) + eps(pT(izin + 1));
    end
    kT = sum(p(rol == 1 & acik) >= esik);
    kC = sum(p(rol == 2 & acik) >= esik);
    n = kT + kC;
    if n == 0
        pk = 1;
    else
        pm = binopdf(0:n, n, sC / (sT + sC));
        pk = min(1, sum(pm(pm <= pm(kC + 1) * (1 + 1e-9))));
    end
    ileri = rol == 3 & p >= esik;
    bul = false(size(liste, 1), 1);
    for j = 1:size(liste, 1)
        bul(j) = any(ileri & dosya == liste(j, 1) & abs(t - liste(j, 2)) <= TOL);
    end
    ml = [esik sum(bul) kT kC pk];
    fark = max([abs(ml(1) - py(i, 1)) / max(abs(py(i, 1)), 1e-12), abs(ml(2:5) - py(i, 2:5))]);
    fprintf('%-4s esik %.10g  bulunan %2d/24  T_ustu %d  C_ustu %d  kalibrasyon P %.4g (%s %s)  en buyuk fark %.2g\n', ...
        adlar{i}, esik, sum(bul), kT, kC, pk, kapi_C{i}, ternary(pk >= 0.01), fark);
    if i == 1
        fprintf('     G1: E bulunan %d/24 (esik 23): %s\n', sum(bul), ternary(sum(bul) >= 23));
    else
        c = sum(bul & ~bul_N); b = sum(bul_N & ~bul);
        if b + c == 0, pmc = 1; else, pmc = 1 - binocdf(c - 1, b + c, 0.5); end
        f2 = max(abs([c b pmc] - py(3, 1:3)));
        fprintf('     G2: yalniz E_N %d, yalniz N %d, tek yonlu McNemar P %.4g (%s)  en buyuk fark %.2g\n', ...
            c, b, pmc, ternary(pmc < 0.05), f2);
        fark = max(fark, f2);
    end
    gecti = gecti && fark <= 1e-9;
end
if gecti, fprintf('75a CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('75a CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function s = ternary(v)
if v, s = 'TUTTU'; else, s = 'TUTMADI'; end
end
