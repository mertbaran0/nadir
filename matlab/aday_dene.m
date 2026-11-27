% aday_dene.m - aday_ara cekirdegi (10. dal): tek DM icin dedispersiyon, YALNIZ tum aktif kanallarin katki verdigi
% bolgede (kuyruk disarida) adimli kayan medyan taban + MAD sigma + kutu taramasi. gercek_dogrulama.m yardimcisi.
function [snr, t0, w] = aday_dene(veri, f, tsamp, dm, pencere, KUTU, K_DM, aktif)
    [nc, n] = size(veri);
    kay = round(K_DM * dm * (f.^-2 - f(1)^-2) / tsamp);
    seri = zeros(1, n);
    for c = 1:nc
        sh = kay(c);
        if sh < n
            seri(1:n-sh) = seri(1:n-sh) + veri(c, sh+1:n);
        end
    end
    gecerli = n - max(kay(aktif));
    seri = seri(1:gecerli);
    n = gecerli;
    ad = max(floor(pencere / 4), 1);
    merk = 0:ad:n-1;
    m = zeros(size(merk));
    for i = 1:numel(merk)
        c0 = merk(i);
        lo = max(c0 - floor(pencere / 2), 0);
        hi = min(c0 + floor(pencere / 2), n - 1);
        m(i) = median(seri(lo+1:hi+1));
    end
    if numel(merk) > 1
        tb = interp1(merk, m, 0:n-1, 'linear');
        tb(isnan(tb)) = m(end);
    else
        tb = m(1) * ones(1, n);
    end
    r = seri - tb;
    sig = 1.4826 * median(abs(r - median(r)));
    S = [0 cumsum(r)];
    snr = -Inf; t0 = 0; w = KUTU(1);
    for k = 1:numel(KUTU)
        ww = KUTU(k);
        if ww >= n
            break
        end
        top = S(ww+1:end) - S(1:end-ww);
        [v, i] = max(top);
        s = v / (sig * sqrt(ww));
        if s > snr
            snr = s; t0 = i - 1; w = ww;
        end
    end
end
