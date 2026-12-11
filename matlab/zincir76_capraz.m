% zincir76_capraz.m
% 76: zincirin basindaki A0 tur profilinin kanal sayisi denetimi (bayt akisini n ile katlama) MATLAB'da BAGIMSIZ yeniden
% hesaplanir: her Lovell dosyasinin ilk 4 MB'i icin n-8..n+8 periyotlarinda (konum ortalamalarinin varyansi) /
% (gurultuden beklenen varyans) ve oran = ist(n) / max(ist(n-1), ist(n+1)). Girdi: data/zincir76/matlab/
% (py -I -X utf8 gercek/zincir_bas.py matlab). Yalniz ASCII; toolbox gerektirmez.

function zincir76_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'zincir76', 'matlab');
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
enb = 0; gecen = 0;
for i = 1:size(py, 1)
    fid = fopen(fullfile(k, sprintf('d%02d.bin', i)), 'r');
    x = double(fread(fid, inf, 'uint8=>uint8'));
    fclose(fid);
    n = py(i, 1);
    st = zeros(1, 17);
    for j = 1:17
        p = n - 9 + j;
        kk = floor(numel(x) / p);
        y = reshape(x(1:kk * p), p, kk)';
        st(j) = var(mean(y, 1), 1) / max(var(y(:), 1) / kk, 1e-300);
    end
    oran = st(9) / max([st(8), st(10), 1e-300]);
    [~, eniyi] = max(st);
    ok = (eniyi == 9) && (oran >= 10);
    gecen = gecen + ok;
    f = max(abs([oran st] - py(i, 2:end)) ./ max(abs(py(i, 2:end)), 1e-12));
    enb = max(enb, f);
    fprintf('dosya %2d  n %d  oran %.6g  denetim %s  bagil fark %.2g\n', i, n, oran, ternary(ok), f);
end
fprintf('kanal sayisi denetimi gecen: %d/%d\n', gecen, size(py, 1));
if enb <= 1e-9, fprintf('76 CAPRAZ DOGRULAMASI: GECTI (en buyuk bagil fark %.2g)\n', enb);
else, fprintf('76 CAPRAZ DOGRULAMASI: KALDI (en buyuk bagil fark %.2g)\n', enb); end
end

function s = ternary(v)
if v, s = 'GECTI'; else, s = 'KALDI'; end
end
