% zincir77_capraz.m
% 77: A8 kaynak baglama. MATLAB'da BAGIMSIZ yeniden hesaplanir: DM penceresi [P2.5(katalog) - d, P97.5(katalog) + d],
% d = P97.5(|DM hatasi|) (numpy dogrusal ara deger yuzdeligi elle); her dosyanin FRB 121102'ye (RA 05:31:58.70,
% Dec +33:08:52.5) acisal ayrimi; Python'un H1 kumesi uzerinde esik (d33-d40 saatte 1 yanlis alarm), kalibrasyon P
% (d41-d44) ve bulunan. Girdi: data/zincir77/matlab/ (py -I -X utf8 gercek/zincir_a8.py matlab). Toolbox gerektirmez.

function zincir77_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'zincir77', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
kat = dlmread(fullfile(k, 'katalog_dm.csv'));
hat = abs(dlmread(fullfile(k, 'hata.csv')));
d = yuzdelik(hat, 97.5);
lo = yuzdelik(kat, 2.5) - d; hi = yuzdelik(kat, 97.5) + d;
f1 = max(abs([lo hi d] - py(1, 1:3)) ./ max(abs(py(1, 1:3)), 1e-12));
fprintf('pencere [%.6f, %.6f]  delta %.6f  (katalog %d, hata %d)  bagil fark %.2g\n', lo, hi, d, numel(kat), numel(hat), f1);
kon = dlmread(fullfile(k, 'konum.csv'), ',');
ra0 = (5 + 31/60 + 58.70/3600) * 15; de0 = 33 + 8/60 + 52.5/3600;
ay = zeros(size(kon, 1), 1);
for i = 1:size(kon, 1)
    r1 = kon(i, 1) * pi / 180; d1 = kon(i, 2) * pi / 180; r2 = ra0 * pi / 180; d2 = de0 * pi / 180;
    h = sin((d2 - d1) / 2)^2 + cos(d1) * cos(d2) * sin((r2 - r1) / 2)^2;
    ay(i) = 2 * asin(min(1, sqrt(h))) * 180 / pi * 60;
end
f3 = abs(max(ay) - py(3, 1)) / max(py(3, 1), 1e-12);
fprintf('B1: bagli %d/%d (ayrim <= 6 yay dk), en buyuk ayrim %.6f yay dk  bagil fark %.2g\n', sum(ay <= 6), numel(ay), max(ay), f3);
liste = dlmread(fullfile(k, 'liste.csv'), ',');
saat = dlmread(fullfile(k, 'parametre.csv'), ',');
x = dlmread(fullfile(k, 'E_oto.csv'), ',');
rol = x(:, 1); acik = x(:, 2) == 1; dosya = x(:, 3); t = x(:, 4); p = x(:, 5);
sT = 8 * saat; sC = 4 * saat;
pT = sort(p(rol == 1 & acik), 'descend');
izin = floor(sT);
if numel(pT) <= izin, esik = 0; else, esik = pT(izin + 1) + eps(pT(izin + 1)); end
kT = sum(p(rol == 1 & acik) >= esik); kC = sum(p(rol == 2 & acik) >= esik); n = kT + kC;
if n == 0, pk = 1; else
    pm = ikiterim(0:n, n, sC / (sT + sC));
    pk = min(1, sum(pm(pm <= pm(kC + 1) * (1 + 1e-9))));
end
ileri = rol == 3 & p >= esik;
bul = false(size(liste, 1), 1);
for j = 1:size(liste, 1)
    bul(j) = any(ileri & dosya == liste(j, 1) & abs(t - liste(j, 2)) <= 0.05);
end
ml = [esik sum(bul) kT kC pk];
f2 = max([abs(ml(1) - py(2, 1)) / max(abs(py(2, 1)), 1e-12), abs(ml(2:5) - py(2, 2:5))]);
fprintf('E_oto esik %.10g  bulunan %d/24  T_ustu %d  C_ustu %d  P %.4g  fark %.2g\n', esik, sum(bul), kT, kC, pk, f2);
fprintf('B3 (P >= 0.01): %s   B4 (>= 23/24): %s\n', ternary(pk >= 0.01), ternary(sum(bul) >= 23));
if max([f1 f2 f3]) <= 1e-9, fprintf('77 CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('77 CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function q = yuzdelik(x, p)
% numpy.percentile varsayilani: sirali x, konum (n-1)*p/100 (0 tabanli), dogrusal ara deger.
x = sort(x(:)); n = numel(x);
h = (n - 1) * p / 100; a = floor(h); b = min(a + 1, n - 1);
q = x(a + 1) + (h - a) * (x(b + 1) - x(a + 1));
end

function p = ikiterim(k, n, q)
p = exp(gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1) + k .* log(q) + (n - k) .* log(1 - q));
end

function s = ternary(v)
if v, s = 'TUTTU'; else, s = 'TUTMADI'; end
end
