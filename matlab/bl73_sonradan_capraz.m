% bl73_sonradan_capraz.m
% 73. dal erratumu (SONRADAN, kor degil): liste MJD sutununa gun (57991) eklenince taramaya dusen darbeler; ATel #10675
% zamanlarinin dondurulmus S/N esiginde eslesmesi; Zhang Tablo 2 'saniye' sutununun ham ve dogrusal kayma duzeltilmis
% eslesmesi. Listeler CSV'lerden burada AYRICA okunur; adaylar ve tarama zamanlari Python'un yazdigi duz metinden
% (py -I -X utf8 gercek/bl73_sonradan.py matlab). R2015a: cift tirnak, jsondecode, readtable yok.

function bl73_sonradan_capraz()
kok = fileparts(fileparts(mfilename('fullpath')));
k = fullfile(kok, 'data', 'bl73', 'matlab_sonradan');
L = fullfile(kok, 'data', 'bl73_liste');
A = dlmread(fullfile(k, 'adaylar.csv'), ',');          % tarama, t, w, snr
T = dlmread(fullfile(k, 'tarama.csv'), ',');           % tstart, sure
py = dlmread(fullfile(k, 'beklenen_py.csv'), ',');
E = py(1); TOL = 0.2;
ofs = (T(2, 1) - T(1, 1)) * 86400;

% Zhang CSV: MJD ve saniye sutunlari
f = fopen(fullfile(L, 'zhang2018_tablo2.csv'), 'r');
ad = strsplit(strtrim(fgetl(f)), ',');
km = find(strcmp(ad, 'Bary_TOA(MJD)')); ks = find(strcmp(ad, 'Bary_TOA(sec)'));
mjd = []; sec = [];
while true
    s = fgetl(f);
    if ~ischar(s), break; end
    p = strsplit(s, ',');
    if numel(p) >= max(km, ks) && ~isnan(str2double(p{km}))
        mjd(end + 1) = str2double(p{km}); sec(end + 1) = str2double(p{ks}); %#ok<AGROW>
    end
end
fclose(f);

% 1) gun eklenerek
lt = []; ln = [];
for i = 1:numel(mjd)
    for j = 1:2
        t = (57991 + mjd(i) - T(j, 1)) * 86400;
        if t >= 0 && t <= T(j, 2), lt(end + 1) = t; ln(end + 1) = j; break; end %#ok<AGROW>
    end
end
n1 = numel(lt); e1 = eslesme(ln, lt, A, -Inf, TOL);

% 2) ATel
f = fopen(fullfile(L, 'atel10675.csv'), 'r');
at = []; an = [];
while true
    s = fgetl(f);
    if ~ischar(s), break; end
    if isempty(s) || s(1) == '#' || strncmp(s, 'burst', 5), continue; end
    p = strsplit(s, ',');
    at(end + 1) = str2double(p{4}); an(end + 1) = 1 + strcmp(p{1}(1:2), '12'); %#ok<AGROW>
end
fclose(f);
e2 = eslesme(an, at, A, E, TOL);

% 3) Zhang saniye sutunu
zt = []; zn = [];
for i = 1:numel(sec)
    if sec(i) <= T(1, 2), zt(end + 1) = sec(i); zn(end + 1) = 1; %#ok<AGROW>
    elseif sec(i) - ofs >= 0 && sec(i) - ofs <= T(2, 2), zt(end + 1) = sec(i) - ofs; zn(end + 1) = 2; end %#ok<AGROW>
end
e3 = eslesme(zn, zt, A, E, TOL);
ta = at + (an == 2) * ofs; x = []; y = [];
for i = 1:numel(ta)
    [d, j] = min(abs(sec - ta(i)));
    if d < 0.45, x(end + 1) = ta(i); y(end + 1) = sec(j) - ta(i); end %#ok<AGROW>
end
c = polyfit(x, y, 1);
zm = zt + (zn == 2) * ofs;
e4 = eslesme(zn, zt - polyval(c, zm), A, E, TOL);

% 4) Gajjar ve ark. 2018 Tablo 1'in 21 darbesi: Zhang listesindeki satir numaralari (Burst_index = satir sirasi);
%    zaman Zhang MJD sutunundan (tablonun kendisi depoda tutulmaz). ATel ile ortak darbelerden dogrusal esleme.
f = fopen(fullfile(L, 'gajjar2018_zhang_satir.csv'), 'r'); gf = [];
while true
    s = fgetl(f);
    if ~ischar(s), break; end
    if isempty(s) || s(1) == '#' || strncmp(s, 'pulse', 5), continue; end
    p = strsplit(s, ','); gf(end + 1) = mjd(str2double(p{2})); %#ok<AGROW>
end
fclose(f);
gs = (gf - gf(1)) * 86400; tas = sort(ta); gx = []; gy = [];
for i = 1:numel(tas)
    [d, j] = min(abs(gs + tas(1) - tas(i)));
    if d < 0.5, gx(end + 1) = gs(j); gy(end + 1) = tas(i); end %#ok<AGROW>
end
cg = polyfit(gx, gy, 1); tg = polyval(cg, gs); gn = 1 + (tg >= ofs); tg = tg - (gn == 2) * ofs;
g1 = eslesme(gn, tg, A, -Inf, TOL); g2 = eslesme(gn, tg, A, E, TOL);
fprintf('Gajjar 2018: %d darbe, her S/N %d, esik ustu %d   (Python %d, %d, %d)\n', numel(gf), g1, g2, py(10), py(11), py(12));
ml = [E n1 e1 e2 numel(zt) e3 c(1) c(2) e4 numel(gf) g1 g2];
fprintf('gun eklenince taramada %d, eslesen (her S/N) %d   (Python %d, %d)\n', n1, e1, py(2), py(3));
fprintf('ATel: esik ustu eslesen %d / %d   (Python %d)\n', e2, numel(at), py(4));
fprintf('Zhang saniye: taramada %d, ham esik ustu %d, kayma %.4e s/s %+.4f s, duzeltilmis esik ustu %d   (Python %d, %d, %d)\n', ...
    numel(zt), e3, c(1), c(2), e4, py(5), py(6), py(9));
fark = max([abs(ml([2:6 9:12]) - py([2:6 9:12])), abs(ml(7) - py(7)) / abs(py(7)), abs(ml(8) - py(8))]);
fprintf('en buyuk fark %.2g\n', fark);
if fark <= 1e-6, fprintf('73. DAL SONRADAN CAPRAZ DOGRULAMASI: GECTI\n'); else, fprintf('73. DAL SONRADAN CAPRAZ DOGRULAMASI: KALDI\n'); end
end

function n = eslesme(no, t, A, E, TOL)
n = 0;
for i = 1:numel(t)
    s = A(:, 1) == no(i) & A(:, 4) >= E & abs(A(:, 2) - t(i)) <= TOL + A(:, 3) / 2;
    n = n + any(s);
end
end
