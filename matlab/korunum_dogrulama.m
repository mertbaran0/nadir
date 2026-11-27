% korunum_dogrulama.m
% Python cekirdeginin korunum hesabini MATLAB'da BAGIMSIZ olarak tekrarlar (denetim 3 ve 6).
% Girdi: data/matlab/*.csv (araclar/matlab_icin_disa_aktar.py uretir). Calisma klasoru: proje koku.
% Not: eski MATLAB surumleriyle uyum icin dlmread kullanilir; dosya yalniz ASCII karakter icerir.

% === Python'un bastigi iki satiri buraya yapistirin (NaN yerine) ===
py_recombine_hata = 1.1424599505196418e-16;
py_ters_iz_korelasyonu = 1.2052923275559432e-06;
% ===================================================================

CROSS_LANG_TOL = 1e-7;   % cekirdek/ayarlar.py ile ayni; baslangic degeri, kalibre edilecek

% Proje kokunu bu betigin konumundan bul (MATLAB'in calisma klasorunden bagimsiz)
kok = fileparts(fileparts(mfilename('fullpath')));
klasor = fullfile(kok, 'data', 'matlab');
fprintf('CSV klasoru: %s\n', klasor);
if ~exist(fullfile(klasor, 'orijinal.csv'), 'file')
    error('CSV bulunamadi. Once terminalde: python araclar/matlab_icin_disa_aktar.py');
end

orijinal   = dlmread(fullfile(klasor, 'orijinal.csv'), ',');
bilesenler = dlmread(fullfile(klasor, 'bilesenler.csv'), ',');
kalinti    = dlmread(fullfile(klasor, 'kalinti.csv'), ',');

fprintf('Boyutlar: orijinal %d, bilesen %d x %d, kalinti %d\n', ...
        numel(orijinal), size(bilesenler, 1), size(bilesenler, 2), numel(kalinti));

% Denetim 3: orijinal = sum(bilesenler) + kalinti
yeniden = sum(bilesenler, 2) + kalinti;
ml_recombine_hata = max(abs(orijinal - yeniden)) / max(abs(orijinal));

% Denetim 6 (b): kalinti ile son bilesen (sinus) arasindaki korelasyon
R = corrcoef(kalinti, bilesenler(:, end));
ml_ters_iz_korelasyonu = R(1, 2);

fprintf('MATLAB recombine_hata      = %.17g\n', ml_recombine_hata);
fprintf('MATLAB ters_iz_korelasyonu = %.17g\n', ml_ters_iz_korelasyonu);

if isnan(py_recombine_hata) || isnan(py_ters_iz_korelasyonu)
    fprintf('\nPython degerleri yapistirilmadi; karsilastirma yapilmadi.\n');
    return
end

farklar = [abs(ml_recombine_hata - py_recombine_hata), ...
           abs(ml_ters_iz_korelasyonu - py_ters_iz_korelasyonu)];
adlar = {'recombine_hata', 'ters_iz_korelasyonu'};
for i = 1:2
    if farklar(i) <= CROSS_LANG_TOL
        durum = 'GECTI';
    else
        durum = 'KALDI';
    end
    fprintf('%-22s fark = %.3e  ->  %s\n', adlar{i}, farklar(i), durum);
end
