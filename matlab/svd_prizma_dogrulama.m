% svd_prizma_dogrulama.m
% SVD prizmayi (12. dal, moduller/rf/zemin.py) MATLAB'da BAGIMSIZ tekrarlar: aktif kanallar (tumu sifir olmayan),
% sigma = medyan_kanal(1.4826 * MAD(ardisik fark)) / sqrt(2), SVD, Marchenko-Pastur siniri sigma*(sqrt(C)+sqrt(T)),
% siniri asan k kip zemin bileseni. Python bileseniyle karsilastirir; korunum (x = temiz + bilesen) zaten Python testinde.
% Girdi: data/matlab_svd/*.csv (araclar/svd_matlab_icin.py uretir). Yalniz ASCII; dlmread.

TOL = 1e-8;   % bilesen buyuklugune gore goreli
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_svd');
fprintf('CSV klasoru: %s\n', k);
adlar = strsplit(strtrim(fileread(fullfile(k, 'durumlar.txt'))), sprintf('\n'));
gecti = true;
for i = 1:numel(adlar)
    ad = strtrim(adlar{i});
    x = dlmread(fullfile(k, [ad '_x.csv']), ',');
    bp = dlmread(fullfile(k, [ad '_b.csv']), ',');
    ic = dlmread(fullfile(k, [ad '_ic.csv']), ',');
    a = any(x ~= 0, 2);
    X = x(a, :);
    d = diff(X, 1, 2);
    md = median(d, 2);
    mad = median(abs(d - repmat(md, 1, size(d, 2))), 2);
    sig = median(1.4826 * mad) / sqrt(2);
    [U, S, V] = svd(X, 'econ');
    s = diag(S);
    kk = sum(s > sig * (sqrt(size(X, 1)) + sqrt(size(X, 2))));
    b = zeros(size(x));
    if kk > 0
        b(a, :) = U(:, 1:kk) * S(1:kk, 1:kk) * V(:, 1:kk)';
    end
    fark = max(abs(b(:) - bp(:))) / max(max(abs(bp(:))), 1e-12);
    ok = abs(sig - ic(1)) < 1e-10 * max(sig, 1) && kk == ic(2) && fark < TOL;
    if ok
        durum = 'tamam';
    else
        durum = 'FARKLI';
    end
    fprintf('%-14s boyut %dx%d  sigma %.6f (Py %.6f)  k %d (Py %d)  goreli fark %.2e  %s\n', ad, size(x, 1), ...
        size(x, 2), sig, ic(1), kk, ic(2), fark, durum);
    gecti = gecti && ok;
end
if gecti
    fprintf('\nSVD PRIZMA DOGRULAMASI: GECTI\n');
else
    fprintf('\nSVD PRIZMA DOGRULAMASI: KALDI\n');
end

