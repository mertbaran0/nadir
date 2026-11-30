% merdiven74_capraz.m
% 74. dal A kismi: islem merdiveni (L0 ham, L1 maske, L2 norm, L3 norm+SVD), Ft (motor adaylari, temiz goruntu), F ve H72
% (72. dal) icin esik (esik dunyalari d33-d40 saatte 1 yanlis alarm), denetim kalibrasyonu (d41-d44), sinama darbelerini
% bulma, R0 (L3 ile H72 ayni kume) ve M1-M4 tek yonlu McNemar MATLAB'da BAGIMSIZ yeniden hesaplanir.
% Girdi: data/merdiven74/matlab/ (py -I -X utf8 gercek/merdiven_74.py matlab). Maske (acik sutunu) Python'dan gelir.
% Yalniz ASCII; dlmread (R2015a).

function merdiven74_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'merdiven74', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
ci = dlmread(fullfile(k, 'ciftler.csv'), ',');
liste = dlmread(fullfile(k, 'liste.csv'), ',');
saat = dlmread(fullfile(k, 'parametre.csv'), ',');
adlar = {'L0', 'L1', 'L2', 'L3', 'Ft', 'F', 'H72'};
TOL = 0.05; sT = 8 * saat; sC = 4 * saat;
gecti = true;
BUL = false(size(liste, 1), numel(adlar));
for i = 1:numel(adlar)
    x = dlmread(fullfile(k, [adlar{i} '.csv']), ',');
    rol = x(:, 1); acik = x(:, 2) == 1; dosya = x(:, 3); t = x(:, 4); p = x(:, 5); yg = x(:, 6);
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
    for j = 1:size(liste, 1)
        BUL(j, i) = any(ileri & dosya == liste(j, 1) & abs(t - liste(j, 2)) <= TOL + yg);
    end
    ml = [esik sum(BUL(:, i)) kT kC pk];
    fark = max([abs(ml(1) - py(i, 1)) / max(abs(py(i, 1)), 1e-12), abs(ml(2:5) - py(i, 2:5))]);
    fprintf('%-4s esik %.10g  bulunan %2d/24  T_ustu %d  C_ustu %d  kalibrasyon P %.4g  en buyuk fark %.2g\n', ...
        adlar{i}, esik, sum(BUL(:, i)), kT, kC, pk, fark);
    gecti = gecti && fark <= 1e-9;
end
ayni = isequal(BUL(:, 4), BUL(:, 7));
fprintf('R0: L3 %d, H72 %d, ayni kume %d (%s)\n', sum(BUL(:, 4)), sum(BUL(:, 7)), ayni, ternary(ayni));
kapilar = {'M1', 'M2', 'M3', 'M4'};
for g = 1:4
    e = BUL(:, ci(g, 1)); y = BUL(:, ci(g, 2));
    c = sum(y & ~e); b = sum(e & ~y);
    if b + c == 0, pmc = 1; else, pmc = 1 - binocdf(c - 1, b + c, 0.5); end
    fprintf('%s: %s -> %s  yalniz yeni %d, yalniz eski %d, tek yonlu McNemar P %.4g (%s)\n', kapilar{g}, ...
        adlar{ci(g, 1)}, adlar{ci(g, 2)}, c, b, pmc, ternary(pmc < 0.05));
    gecti = gecti && c == ci(g, 3) && b == ci(g, 4) && abs(pmc - ci(g, 5)) <= 1e-9;
end
if gecti, fprintf('74. DAL CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('74. DAL CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function s = ternary(v)
if v, s = 'TUTTU'; else, s = 'TUTMADI'; end
end
