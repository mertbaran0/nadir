% dunya_dogrulama.m
% Sifir dunya donusumunu (15. dal, gercek/dunya.py) MATLAB'da BAGIMSIZ kurar:
%   aktif kanallar (f >= 1124.53125 MHz) bitisik 5 bloga bolunur (ilk mod(n,5) blok bir kanal fazla alir),
%   her blok kendi icinde ters cevrilir, bloklar verilen sirayla dizilir; diger kanallar yerinde kalir.
% Python'un donusturdugu matris ve maskeyle karsilastirir; ayrica hicbir blogun eski yerinde kalmadigini ve
% sifir DM toplaminin (tum kanallarin ayni andaki toplami) degismedigini denetler.
% Girdi: data/matlab_dunya/*.csv (araclar/dunya_matlab_icin.py uretir). Yalniz ASCII; dlmread; yerel fonksiyon yok.

BLOK = 5;
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_dunya');
fprintf('CSV klasoru: %s\n', k);
f = dlmread(fullfile(k, 'f.csv'), ','); f = f(:);
x = dlmread(fullfile(k, 'x.csv'), ',');
maske = dlmread(fullfile(k, 'maske.csv'), ','); maske = maske(:);
dunyalar = dlmread(fullfile(k, 'dunyalar.csv'), ',');

aktif = find(f >= 1124.53125 - 1e-6);
n = numel(aktif);
taban = floor(n / BLOK); artan = mod(n, BLOK);
boy = taban * ones(1, BLOK); boy(1:artan) = boy(1:artan) + 1;
son = cumsum(boy); bas = son - boy + 1;
fprintf('aktif kanal: %d, blok boylari: %s\n', n, mat2str(boy));

gecti = true;
for i = 1:numel(dunyalar)
    d = dunyalar(i);
    sira = dlmread(fullfile(k, sprintf('sira_%d.csv', d)), ',');
    yp = dlmread(fullfile(k, sprintf('y_%d.csv', d)), ',');
    mp = dlmread(fullfile(k, sprintf('maske_%d.csv', d)), ','); mp = mp(:);
    yeni = [];
    for b = sira(:)'
        blok = aktif(bas(b):son(b));
        yeni = [yeni; flipud(blok(:))];
    end
    y = x; y(aktif, :) = x(yeni, :);
    m = maske; m(aktif) = maske(yeni);
    fark = max(abs(y(:) - yp(:)));
    yerinde = any(sira(:)' == 1:BLOK);
    dm0 = max(abs(sum(y, 1) - sum(x, 1)));
    ok = fark == 0 && all(m == mp) && ~yerinde && dm0 < 1e-12;
    if ok
        durum = 'tamam';
    else
        durum = 'FARKLI';
    end
    fprintf('dunya %2d  sira %s  en buyuk fark %.1e  maske ayni %d  yerinde kalan blok %d  sifir-DM farki %.1e  %s\n', ...
        d, mat2str(sira(:)'), fark, all(m == mp), yerinde, dm0, durum);
    gecti = gecti && ok;
end
if gecti
    fprintf('\nDUNYA DONUSUMU DOGRULAMASI: GECTI\n');
else
    fprintf('\nDUNYA DONUSUMU DOGRULAMASI: KALDI\n');
end
