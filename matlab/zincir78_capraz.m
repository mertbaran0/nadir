% zincir78_capraz.m
% 78: A2 yonetici Lovell zincirinde. Python'un verdigi sinif etiketleri ve puanlar uzerinde MATLAB'da BAGIMSIZ: (1) butce
% dagitiminin en iyi degeri KABA KUVVETLE (uc sinifa butun izin bolusumleri), (2) Python'un izin paylarindan sinif esikleri,
% (3) kuresel esik, (4) C kalibrasyonu, (5) bulunan darbeler, (6) ayri tutulan eklemelerde tek yonlu McNemar.
% Girdi: data/zincir78/matlab/ (py -I -X utf8 gercek/zincir_a2.py matlab). Toolbox gerektirmez.

function zincir78_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'zincir78', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
liste = dlmread(fullfile(k, 'liste.csv'), ',');
tum = dlmread(fullfile(k, 'parametre.csv'), ',');
sT = 8 * tum; sC = 4 * tum; izin = floor(sT);
adlar = {'Y_E', 'Y_S'};
enb = 0;
for i = 1:2
    x = dlmread(fullfile(k, [adlar{i} '_satir.csv']), ',');
    rol = x(:, 1); acik = x(:, 2) == 1; dosya = x(:, 3); t = x(:, 4); p = x(:, 5); c = x(:, 6);
    h = dlmread(fullfile(k, [adlar{i} '_hedef.csv']), ',');
    a = dlmread(fullfile(k, [adlar{i} '_ayri.csv']), ',');
    arka = cell(1, 3);
    for s = 0:2, arka{s + 1} = sort(p(rol == 1 & acik & c == s), 'descend'); end
    % (1) kaba kuvvet
    en = -1;
    for m0 = 0:izin, for m1 = 0:(izin - m0), for m2 = 0:(izin - m0 - m1)
        m = [m0 m1 m2]; f = 0;
        for s = 1:3, f = f + sum(h(h(:, 2) == s - 1, 1) >= esikf(arka{s}, m(s))); end
        en = max(en, f);
    end, end, end
    havuz = sort([arka{1}; arka{2}; arka{3}], 'descend');
    tk = esikf(havuz, izin);
    kur = sum(h(:, 1) >= tk);
    yon = py(i, 17) == 1;
    if yon
        pay = py(i, 1:3);
        es = [esikf(arka{1}, pay(1)) esikf(arka{2}, pay(2)) esikf(arka{3}, pay(3))];
        hb = en;
    else
        es = [tk tk tk];
        hb = kur;
    end
    % (4)-(5)
    E = es(c + 1)';
    kT = sum(rol == 1 & acik & p >= E); kC = sum(rol == 2 & acik & p >= E); n = kT + kC;
    if n == 0, pk = 1; else
        pm = ikiterim(0:n, n, sC / (sT + sC)); pk = min(1, sum(pm(pm <= pm(kC + 1) * (1 + 1e-9))));
    end
    bul = false(size(liste, 1), 1); bulk = bul;
    ileri = rol == 3;
    for j = 1:size(liste, 1)
        es_j = ileri & dosya == liste(j, 1) & abs(t - liste(j, 2)) <= 0.05;
        bul(j) = any(es_j & p >= E); bulk(j) = any(es_j & p >= tk);
    end
    % (6)
    yy = a(:, 1) == 1 & a(:, 2) >= es(a(:, 3) + 1)'; yk = a(:, 1) == 1 & a(:, 2) >= tk;
    b1 = sum(yy & ~yk); b0 = sum(yk & ~yy);
    if b1 + b0 == 0, pm2 = 1; else, pm2 = sum(ikiterim(b1:(b1 + b0), b1 + b0, 0.5)); end
    es_py = py(i, 5:7); es_py(es_py < -1e299) = -Inf;
    v_ml = [hb kT kC pk sum(bul) sum(bulk) b1 b0 pm2];
    v_py = [py(i, 4) py(i, 9:16)];
    fe = max(abs(es(isfinite(es)) - es_py(isfinite(es_py))) ./ max(abs(es_py(isfinite(es_py))), 1e-12));
    if isempty(fe), fe = 0; end
    f = max([abs(v_ml - v_py) ./ max(abs(v_py), 1), fe, abs(tk - py(i, 8)) / abs(py(i, 8))]);
    enb = max(enb, f);
    fprintf('%s: kullan %s  esik [%.4f %.4f %.4f]  kuresel %.4f  hedef %d (kaba kuvvet en iyi %d, kuresel %d)\n', ...
        adlar{i}, ternary2(yon), es(1), es(2), es(3), tk, hb, en, kur);
    fprintf('     T %d  C %d  P %.4g  bulunan %d/24 (kuresel %d/24)  ayri: yalniz yonetici %d, yalniz kuresel %d, P %.3g  fark %.2g\n', ...
        kT, kC, pk, sum(bul), sum(bulk), b1, b0, pm2, f);
end
if enb <= 1e-9, fprintf('78 CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('78 CAPRAZ DOGRULAMASI: KALDI (fark %.2g)\n', enb); end
end

function e = esikf(az, m)
% sinifta en cok m arka plan asimina izin veren esik (asim: puan >= esik)
if m < numel(az), e = az(m + 1) + eps(az(m + 1)); else, e = -Inf; end
end

function p = ikiterim(k, n, q)
p = exp(gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1) + k .* log(q) + (n - k) .* log(1 - q));
end

function s = ternary2(v)
if v, s = 'yonetici'; else, s = 'kuresel'; end
end
