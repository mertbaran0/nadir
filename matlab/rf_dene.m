% rf_dene.m - tek DM icin dedispersiyon + yerel taban + kutu taramasi (rf_arama_dogrulama.m yardimcisi)
function [snr, t0, w] = rf_dene(veri, f, tsamp, dm, pencere, KUTU, K_DM)
    [nc, n] = size(veri);
    kay = round(K_DM * dm * (f.^-2 - f(1)^-2) / tsamp);
    seri = zeros(1, n);
    for c = 1:nc
        sh = kay(c);
        if sh < n
            seri(1:n-sh) = seri(1:n-sh) + veri(c, sh+1:n);
        end
    end
    % yerel taban: adimli kayan medyan + dogrusal ara deger
    ad = max(floor(pencere / 4), 1);
    merk = 0:ad:n-1;
    m = zeros(size(merk));
    for i = 1:numel(merk)
        c0 = merk(i);
        lo = max(c0 - floor(pencere / 2), 0);
        hi = min(c0 + floor(pencere / 2), n - 1);
        m(i) = median(seri(lo+1:hi+1));
    end
    tb = interp1(merk, m, 0:n-1, 'linear');
    tb(isnan(tb)) = m(end);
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
