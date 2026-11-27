% ogrenen_dogrulama.m
% Ogrenen puanlayiciyi (23. dal; cekirdek/ogrenme.py, cekirdek/puanlayici.py) MATLAB'da BAGIMSIZ tekrarlar:
% standartlastirma, model (lojistik ya da tek gizli katmanli tanh MLP), sicaklikla softmax, Mahalanobis acik kume payi U,
% ogrenen dagilimi [(1-U)P, U] ve birlesik puanlayici (kuralin kapsamdaki kutlesi ogrenene gore paylastirilir).
% Girdi: data/gercek/ogrenen/matlab/*.csv (araclar/ogrenen_matlab_icin.py): model parametreleri model_<gun>_*.csv
% (eski surumlerde jsondecode olmadigi icin JSON yerine CSV), ozellikler X ve Python ciktilari.
% 26. dal: asimetrik yabancilik da (tavan, bayrak) karsilastirilir.
% Yalniz ASCII; yerel fonksiyon yok (betik).

TOL = 1e-9;
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'gercek', 'ogrenen');
gunler = {'57644', '57645'};
gecti = true;
for i = 1:numel(gunler)
    g = gunler{i};
    km = fullfile(k, 'matlab');
    meta = dlmread(fullfile(km, ['model_' g '_meta.csv']), ',');   % [tur (0 lojistik, 1 MLP), T, q_alt, q_ust]
    ort = dlmread(fullfile(km, ['model_' g '_ort.csv']), ',');
    sap = dlmread(fullfile(km, ['model_' g '_sap.csv']), ',');
    X = dlmread(fullfile(k, 'matlab', ['X_' g '.csv']), ',');
    Pp = dlmread(fullfile(k, 'matlab', ['P_' g '.csv']), ',');
    Up = dlmread(fullfile(k, 'matlab', ['U_' g '.csv']), ',');
    Op = dlmread(fullfile(k, 'matlab', ['ogrenen_' g '.csv']), ',');
    K = dlmread(fullfile(k, 'matlab', ['kural_' g '.csv']), ',');
    Bp = dlmread(fullfile(k, 'matlab', ['birlesik_' g '.csv']), ',');
    n = size(X, 1);

    % 1) standartlastirma
    z = (X - repmat(ort(:)', n, 1)) ./ repmat(sap(:)', n, 1);

    % 2) model logit'i
    if meta(1) == 0
        tur = 'lojistik';
        W = dlmread(fullfile(km, ['model_' g '_W.csv']), ',');
        b = dlmread(fullfile(km, ['model_' g '_b.csv']), ',');
        L = z * W + repmat(b(:)', n, 1);
    else
        tur = 'mlp';
        W1 = dlmread(fullfile(km, ['model_' g '_W1.csv']), ',');
        b1 = dlmread(fullfile(km, ['model_' g '_b1.csv']), ',');
        W2 = dlmread(fullfile(km, ['model_' g '_W2.csv']), ',');
        b2 = dlmread(fullfile(km, ['model_' g '_b2.csv']), ',');
        H = tanh(z * W1 + repmat(b1(:)', n, 1));
        L = H * W2 + repmat(b2(:)', n, 1);
    end

    % 3) sicaklikla softmax (sayisal kararlilik icin satir en buyugu cikarilir)
    L = L / meta(2);
    L = L - repmat(max(L, [], 2), 1, size(L, 2));
    E = exp(L);
    P = E ./ repmat(sum(E, 2), 1, size(E, 2));

    % 4) Mahalanobis acik kume: en yakin sinif merkezine uzaklik, [q_alt, q_ust] araligina olceklenip kirpilir
    C = dlmread(fullfile(km, ['model_' g '_merkez.csv']), ',');
    S = dlmread(fullfile(km, ['model_' g '_Sinv.csv']), ',');
    d2 = zeros(n, size(C, 1));
    for c = 1:size(C, 1)
        D = z - repmat(C(c, :), n, 1);
        d2(:, c) = sum((D * S) .* D, 2);
    end
    d = sqrt(max(min(d2, [], 2), 0));
    U = min(max((d - meta(3)) / (meta(4) - meta(3)), 0), 1);

    % 5) ogrenen dagilimi: [yanlis_alarm, frb_tek_darbe, BILINMIYOR] = [(1-U)P1, (1-U)P2, U]
    O = [(1 - U) .* P(:, 1), (1 - U) .* P(:, 2), U];

    % 6) birlesik: kuralin kapsamdaki kutlesi m ogrenene gore paylastirilir; BILINMIYOR = kural BIL. + m*U
    if any(K(:, 4) == 0)
        fprintf('UYARI %s: kuralin en olasi imzasi kapsam disinda olan %d satir var (birlesik = kural).\n', g, sum(K(:, 4) == 0));
    end
    m = K(:, 1);
    B = [m .* O(:, 1), m .* O(:, 2), K(:, 3) + m .* O(:, 3)];
    B = B ./ repmat(m + K(:, 2) + K(:, 3), 1, 3);

    e = [max(abs(P(:) - Pp(:))), max(abs(U(:) - Up(:))), max(abs(O(:) - Op(:))), max(abs(B(:) - Bp(:)))];
    fprintf('%s (%s, %d aday): en buyuk fark P %.2e | U %.2e | ogrenen %.2e | birlesik %.2e\n', g, tur, n, e);
    if any(e > TOL)
        gecti = false;
    end

    % 7) asimetrik yabancilik (26. dal): ayni uzaklik, z once tavanla kirpilir (tavan yalniz tayf_kesir icin sonlu)
    tavan = dlmread(fullfile(km, ['model_' g '_tavan.csv']), ',');
    za = min(z, repmat(tavan(:)', n, 1));
    d2a = zeros(n, size(C, 1));
    for c = 1:size(C, 1)
        D = za - repmat(C(c, :), n, 1);
        d2a(:, c) = sum((D * S) .* D, 2);
    end
    da = sqrt(max(min(d2a, [], 2), 0));
    da = min(da, d);   % Ek 2: kural yabancilik eklemez (kirpma iliskili ozelliklerde uzakligi artirabilir)
    Ua = min(max((da - meta(3)) / (meta(4) - meta(3)), 0), 1);
    Oa = [(1 - Ua) .* P(:, 1), (1 - Ua) .* P(:, 2), Ua];
    Ba = [m .* Oa(:, 1), m .* Oa(:, 2), K(:, 3) + m .* Oa(:, 3)];
    Ba = Ba ./ repmat(m + K(:, 2) + K(:, 3), 1, 3);
    bay = double(U > Ua + 1e-9);   % 'egitim siniri asimi' bayragi: kural BILINMIYOR payini dusurdu
    Uap = dlmread(fullfile(km, ['Uasim_' g '.csv']), ',');
    Oap = dlmread(fullfile(km, ['ogrenen_asim_' g '.csv']), ',');
    Bap = dlmread(fullfile(km, ['birlesik_asim_' g '.csv']), ',');
    bayp = dlmread(fullfile(km, ['bayrak_' g '.csv']), ',');
    ea = [max(abs(Ua(:) - Uap(:))), max(abs(Oa(:) - Oap(:))), max(abs(Ba(:) - Bap(:)))];
    nb = sum(bay(:) ~= bayp(:));
    artmadi = all(Ua <= U + 1e-12);
    fprintf('%s asimetrik: en buyuk fark U %.2e | ogrenen %.2e | birlesik %.2e | bayrak uyusmayan %d (bayrakli %d) | U hic artmadi %d\n', ...
        g, ea, nb, sum(bay), artmadi);
    if any(ea > TOL) || nb > 0 || ~artmadi
        gecti = false;
    end
end
if gecti
    fprintf('OGRENEN PUANLAYICI DOGRULAMASI GECTI (tolerans %.0e)\n', TOL);
else
    fprintf('OGRENEN PUANLAYICI DOGRULAMASI KALDI\n');
end
