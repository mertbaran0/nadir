% gram_svd_dogrulama.m
% B4 (38. dal): SVD prizmanin Gram yolunu (gercek/hizli_pencere.py, svd_prizma_gram) MATLAB'da BAGIMSIZ tekrarlar ve
% tam SVD yoluyla karsilastirir. Gram yolu: G = X*X', [U,L] = eig(G), tekil deger = sqrt(L), MP siniri
% sigma*(sqrt(C)+sqrt(T)) ustundeki kipler, zemin = Uk*(Uk'*X). Ayni sigma tanimi (kanal basina ardisik fark MAD).
% Girdi: data/matlab_gram/*.csv (araclar/gram_matlab_icin.py uretir). Yalniz ASCII; dlmread.

TOL = 1e-7;   % bilesen buyuklugune gore goreli
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'matlab_gram');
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
    esik = sig * (sqrt(size(X, 1)) + sqrt(size(X, 2)));
    % 1) Gram yolu
    G = X * X';
    G = (G + G') / 2;
    [U, L] = eig(G);
    s = sqrt(max(diag(L), 0));
    sec = s > esik;
    bg = zeros(size(x));
    if any(sec)
        Uk = U(:, sec);
        bg(a, :) = Uk * (Uk' * X);
    end
    % 2) Tam SVD yolu (12. dal tanimi)
    [Us, Ss, Vs] = svd(X, 'econ');
    ss = diag(Ss);
    kk = sum(ss > esik);
    bs = zeros(size(x));
    if kk > 0
        bs(a, :) = Us(:, 1:kk) * Ss(1:kk, 1:kk) * Vs(:, 1:kk)';
    end
    olcek = max(max(abs(bp(:))), 1e-12);
    f_py = max(abs(bg(:) - bp(:))) / olcek;
    f_svd = max(abs(bg(:) - bs(:))) / olcek;
    ok = sum(sec) == ic(2) && kk == ic(2) && abs(sig - ic(1)) < 1e-10 * max(sig, 1) && f_py < TOL && f_svd < TOL;
    if ok
        durum = 'tamam';
    else
        durum = 'FARKLI';
    end
    fprintf('%-9s boyut %dx%d  k Gram %d / SVD %d / Py %d  fark(Py) %.2e  fark(SVD) %.2e  %s\n', ad, size(x, 1), ...
        size(x, 2), sum(sec), kk, ic(2), f_py, f_svd, durum);
    gecti = gecti && ok;
end
if gecti
    fprintf('\nGRAM SVD DOGRULAMASI: GECTI\n');
else
    fprintf('\nGRAM SVD DOGRULAMASI: KALDI\n');
end
