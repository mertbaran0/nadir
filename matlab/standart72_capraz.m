% standart72_capraz.m
% 72. dal: ag (N), S/N kurali (S), FETCH a (F) ve motorun temizligi + Heimdall + FETCH a (H) icin esik (taze esik
% dunyalarinda d33-d40 saatte 1 yanlis alarm), denetim dunyasi (d41-d44) kalibrasyonu, sinama darbelerini bulma ve N'ye
% karsi tek yonlu McNemar MATLAB'da BAGIMSIZ yeniden hesaplanir. Girdi: data/standart72/matlab/
% (py -I -X utf8 gercek/standart_72.py matlab). Maske (acik sutunu) Python'dan gelir. Yalniz ASCII; dlmread.

function standart72_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'standart72', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
liste = dlmread(fullfile(k, 'liste.csv'), ',');
saat = dlmread(fullfile(k, 'parametre.csv'), ',');     % bir dunyanin maskeli saati
adlar = {'N', 'S', 'F_a', 'H_a'};
kapi_K = {'K1', 'K2', 'K3', 'K4'};
TOL = 0.05; sT = 8 * saat; sC = 4 * saat;
gecti = true;
bul_N = [];
for i = 1:4
    x = dlmread(fullfile(k, [adlar{i} '.csv']), ',');
    rol = x(:, 1); acik = x(:, 2) == 1; dosya = x(:, 3); t = x(:, 4); p = x(:, 5); yg = x(:, 6);
    pT = sort(p(rol == 1 & acik), 'descend');
    izin = floor(1.0 * sT);
    if numel(pT) <= izin
        esik = 0;
    else
        esik = pT(izin + 1) + eps(pT(izin + 1));   % (izin+1)'inci en yuksek puanin hemen ustu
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
        bul(j) = any(ileri & dosya == liste(j, 1) & abs(t - liste(j, 2)) <= TOL + yg);
    end
    if i == 1
        bul_N = bul; b = 0; c = 0; pmc = 1;
    else
        b = sum(bul_N & ~bul); c = sum(bul & ~bul_N);
        if b + c == 0, pmc = 1; else, pmc = 1 - binocdf(b - 1, b + c, 0.5); end
    end
    ml = [esik sum(bul) kT kC b c pmc pk];
    fark = max([abs(ml(1) - py(i, 1)) / max(abs(py(i, 1)), 1e-12), abs(ml(2:8) - py(i, 2:8))]);
    fprintf('%-4s esik %.10g  bulunan %2d/24  T_ustu %d  C_ustu %d  kalibrasyon P %.4g (%s %s)  en buyuk fark %.2g\n', ...
        adlar{i}, esik, sum(bul), kT, kC, pk, kapi_K{i}, ternary(pk >= 0.01), fark);
    if i > 1
        fprintf('     G%d: yalniz N %d, yalniz %s %d, tek yonlu McNemar P %.4g (%s)\n', i - 1, b, adlar{i}, c, pmc, ...
            ternary(pmc < 0.05));
    end
    gecti = gecti && fark <= 1e-9;
end
if gecti, fprintf('72. DAL CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('72. DAL CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function s = ternary(v)
if v, s = 'TUTTU'; else, s = 'TUTMADI'; end
end
