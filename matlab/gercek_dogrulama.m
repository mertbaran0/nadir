% gercek_dogrulama.m
% Gercek veri (FRB 121102, B1 kesiti) arama cekirdegini MATLAB'da BAGIMSIZ tekrarlar: her DM icin dedispersiyon,
% adimli kayan medyan taban, MAD sigma, kutu S/N; 10. dal: yalniz tum aktif kanallarin katki verdigi bolge (aday_dene.m). Python'un DM basina en buyuk S/N vektoru ve en iyi
% adayi ile karsilastirir. Girdi: data/matlab_gercek/*.csv (araclar/gercek_matlab_icin.py uretir). Yalniz ASCII; dlmread.

TOL = 1e-9;
kok = fileparts(fileparts(mfilename('fullpath')));
addpath(fullfile(kok, 'matlab'));
k = fullfile(kok, 'data', 'matlab_gercek');
fprintf('CSV klasoru: %s\n', k);
oku = @(ad) dlmread(fullfile(k, ad), ',');

z = oku('z.csv'); f = oku('frekans.csv'); f = f(:)';
dmler = oku('dmler.csv'); dmler = dmler(:)';
KUTU = oku('kutular.csv'); KUTU = KUTU(:)';
p = oku('parametre.csv'); tsamp = p(1); pencere = p(2); K_DM = p(3);
vb = oku('beklenen_snr.csv'); vb = vb(:)';
eb = oku('beklenen_en_iyi.csv');
fprintf('kesit: %d kanal x %d ornek, %d DM denemesi\n', size(z, 1), size(z, 2), numel(dmler));
aktif = any(z ~= 0, 2)';

v = zeros(size(dmler)); t0s = zeros(size(dmler)); ws = zeros(size(dmler));
for i = 1:numel(dmler)
    [v(i), t0s(i), ws(i)] = aday_dene(z, f, tsamp, dmler(i), pencere, KUTU, K_DM, aktif);
end
[en, j] = max(v);
fV = max(abs(v - vb));
fprintf('DM basina en buyuk S/N, max fark: %.3e\n', fV);
fprintf('en iyi  MATLAB: DM %.4f  t0 %d  W %d  S/N %.6f\n', dmler(j), t0s(j), ws(j), en);
fprintf('en iyi  Python: DM %.4f  t0 %d  W %d  S/N %.6f\n', eb(1), eb(2), eb(3), eb(4));
ayni = abs(dmler(j) - eb(1)) < 1e-9 && t0s(j) == eb(2) && ws(j) == eb(3) && abs(en - eb(4)) < TOL;
if fV < TOL && ayni
    fprintf('SONUC: GECTI (tolerans %.0e)\n', TOL);
else
    fprintf('SONUC: KALDI\n');
end
