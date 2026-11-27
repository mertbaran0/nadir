% sentetik_dogrulama.m
% Sentetik ureticinin DM gecikmesini ve gerceklesen S/N olcumunu MATLAB'da BAGIMSIZ olarak tekrarlar.
% Girdi: data/matlab_sentetik/*.csv (araclar/sentetik_matlab_icin.py uretir). Yalniz ASCII; eski surumler icin dlmread.

% === Python'un bastigi iki satiri buraya yapistirin (NaN yerine) ===
py_gecikme_alt_s = 0.23278546279364076;
py_snr = 39.30361084947333;
% ===================================================================

TOL = 1e-7;              % cekirdek/ayarlar.py CROSS_LANG_TOL
K_DM = 4.148808e3;       % s MHz^2 / (pc cm^-3)
TABAN_PENCERE_KAT = 25;  % sentetik/olcum.py ile ayni

kok = fileparts(fileparts(mfilename('fullpath')));
klasor = fullfile(kok, 'data', 'matlab_sentetik');
fprintf('CSV klasoru: %s\n', klasor);
if ~exist(fullfile(klasor, 'veri.csv'), 'file')
    error('CSV yok. Once terminalde: python araclar/sentetik_matlab_icin.py');
end
veri = dlmread(fullfile(klasor, 'veri.csv'), ',');
f    = dlmread(fullfile(klasor, 'frekans.csv'), ',');
prm  = dlmread(fullfile(klasor, 'parametre.csv'), ',');
f = f(:);
tsamp = prm(1); dm = prm(2); varis = prm(3); w = prm(4);
[nc, n] = size(veri);
fprintf('Boyut: %d kanal x %d ornek, DM %g, w %d ornek\n', nc, n, dm, w);

% --- 1) Dispersiyon gecikmesi (en alt kanal, en ust kanala gore)
gecikme = K_DM * dm * (f.^-2 - f(1)^-2);
ml_gecikme_alt_s = gecikme(end);

% --- 2) Dedispersiyon: her kanali en yakin tamsayi ornek kadar geri kaydir, topla
kay = round(gecikme / tsamp);
seri = zeros(1, n);
for c = 1:nc
    sh = kay(c);
    if sh < n
        seri(1:n-sh) = seri(1:n-sh) + veri(c, sh+1:n);
    end
end

% --- 3) Yerel taban: adimli kayan medyan + dogrusal ara deger
p = TABAN_PENCERE_KAT * w;
adim = max(floor(p / 4), 1);
merk = 0:adim:n-1;
m = zeros(size(merk));
for i = 1:numel(merk)
    c = merk(i);
    lo = max(c - floor(p / 2), 0);
    hi = min(c + floor(p / 2), n - 1);
    m(i) = median(seri(lo+1:hi+1));
end
taban_cizgisi = interp1(merk, m, 0:n-1, 'linear');
taban_cizgisi(isnan(taban_cizgisi)) = m(end);
r = seri - taban_cizgisi;

% --- 4) Kutu S/N
merkez = round(varis / tsamp) + floor(w / 2);   % 0 tabanli indeks
a = merkez - floor(w / 2);
kutu = r(max(a, 0) + 1 : a + w);
disari = true(1, n);
disari(max(merkez - 2 * w, 0) + 1 : min(merkez + 2 * w, n)) = false;
taban = r(disari);
med = median(taban);
sig = 1.4826 * median(abs(taban - med));
ml_snr = (sum(kutu) - numel(kutu) * med) / (sig * sqrt(numel(kutu)));

fprintf('MATLAB gecikme_alt_s = %.17g\n', ml_gecikme_alt_s);
fprintf('MATLAB snr           = %.17g\n', ml_snr);

if isnan(py_gecikme_alt_s) || isnan(py_snr)
    fprintf('\nPython degerleri yapistirilmadi; karsilastirma yapilmadi.\n');
    return
end
farklar = [abs(ml_gecikme_alt_s - py_gecikme_alt_s), abs(ml_snr - py_snr)];
adlar = {'gecikme_alt_s', 'snr'};
for i = 1:2
    if farklar(i) <= TOL
        durum = 'GECTI';
    else
        durum = 'KALDI';
    end
    fprintf('%-15s fark = %.3e  ->  %s\n', adlar{i}, farklar(i), durum);
end
