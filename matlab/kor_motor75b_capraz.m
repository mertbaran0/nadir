% kor_motor75b_capraz.m
% 75b: kor butun motor (kimliksiz tani) kollari E_k, E_kN, E_kN2, S_k ve tutarlilik kolu E icin esik (d33-d40 saatte
% 1 yanlis alarm), denetim dunyasi (d41-d44) kalibrasyonu, sinama darbelerini bulma ve G2 (E_kN2, E_kN'den cok bulur,
% tek yonlu kesin McNemar) MATLAB'da BAGIMSIZ yeniden hesaplanir. Girdi: data/kor75b/matlab/
% (py -I -X utf8 gercek/kor_motor_75b.py matlab). Maske (acik sutunu) Python'dan gelir. Yalniz ASCII; dlmread.
% Statistics Toolbox gerekmez: iki terimli olasilik asagidaki ikiterim (gammaln) ile.

function kor_motor75b_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'kor75b', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
liste = dlmread(fullfile(k, 'liste.csv'), ',');
saat = dlmread(fullfile(k, 'parametre.csv'), ',');
adlar = {'E_k', 'E_kN', 'E_kN2', 'S_k', 'E'};
TOL = 0.05; sT = 8 * saat; sC = 4 * saat;
gecti = true;
B = false(size(liste, 1), numel(adlar));
for i = 1:numel(adlar)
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
        pm = ikiterim(0:n, n, sC / (sT + sC));
        pk = min(1, sum(pm(pm <= pm(kC + 1) * (1 + 1e-9))));
    end
    ileri = rol == 3 & p >= esik;
    for j = 1:size(liste, 1)
        B(j, i) = any(ileri & dosya == liste(j, 1) & abs(t - liste(j, 2)) <= TOL);
    end
    ml = [esik sum(B(:, i)) kT kC pk];
    fark = max([abs(ml(1) - py(i, 1)) / max(abs(py(i, 1)), 1e-12), abs(ml(2:5) - py(i, 2:5))]);
    fprintf('%-6s esik %.10g  bulunan %2d/24  T_ustu %d  C_ustu %d  kalibrasyon P %.4g (%s)  en buyuk fark %.2g\n', ...
        adlar{i}, esik, sum(B(:, i)), kT, kC, pk, ternary(pk >= 0.01), fark);
    gecti = gecti && fark <= 1e-9;
end
fprintf('G1: E_k bulunan %d/24 (esik 23): %s\n', sum(B(:, 1)), ternary(sum(B(:, 1)) >= 23));
c = sum(B(:, 3) & ~B(:, 2)); b = sum(B(:, 2) & ~B(:, 3));
if b + c == 0, pmc = 1; else, pmc = sum(ikiterim(c:(b + c), b + c, 0.5)); end
f2 = max(abs([c b pmc] - py(6, 1:3)));
fprintf('G2: yalniz E_kN2 %d, yalniz E_kN %d, tek yonlu McNemar P %.4g (%s)  en buyuk fark %.2g\n', ...
    c, b, pmc, ternary(pmc < 0.05), f2);
fprintf('G3: E_kN2 bulunan %d/24 (esik 23): %s\n', sum(B(:, 3)), ternary(sum(B(:, 3)) >= 23));
fprintf('Tutarlilik: E bulunan %d/24 (75a: 24/24)\n', sum(B(:, 5)));
gecti = gecti && f2 <= 1e-9;
if gecti, fprintf('75b CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('75b CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function s = ternary(v)
if v, s = 'TUTTU'; else, s = 'TUTMADI'; end
end

function p = ikiterim(k, n, q)
% Iki terimli olasilik P(X = k), X ~ Bin(n, q); gammaln ile (Statistics Toolbox gerektirmez).
p = exp(gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1) + k .* log(q) + (n - k) .* log(1 - q));
end
